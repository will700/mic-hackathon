# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pandas"]
# ///
"""Workstation Job 1: Full-Resolution Label-Free Judge v7 Sweep (born from Fred's 8/10 blind human wins).

STRICT ANTI-LEAKAGE DISCIPLINE:
  - Phase 1: Evaluates all 13 label-free methods ONLY on Fred's `look` half (65 images, 21 sequences).
  - Phase 2 (Pre-registered locked check): Runs ONLY the top 2 winners on `look` (that beat Judge v6
    by >= +1.5 pts per sequence on `look`) ONCE on Fred's untouched `check` half (67 images, 21 seqs).
  - Phase 3 (OOD sanity): Evaluates the top 2 winners on pools of our 8 own trained lamella models
    (data/_work/overnight/t1/lam/) if present on the workstation.
  - NEVER reads the 37 locked team holdout images (hard-asserted).

Usage (repo root):
    uv run workspaces/fred/visual-puzzles/ws_fullres_clues.py --workers 16 --out workspaces/fred/visual-puzzles/out_fullres
    uv run workspaces/fred/visual-puzzles/ws_fullres_clues.py --smoke   # quick 2-image local test
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import pathlib
import sys
import time
import zipfile
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import scipy.ndimage as ndi
import tifffile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
DATA_CANDIDATES = [
    REPO / "data/fibsem",
    pathlib.Path(__import__("subprocess").check_output(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=HERE, text=True).strip()).parent / "data/fibsem",  # the main checkout, when this runs in a worktree
]
DATA_ROOT = next((p for p in DATA_CANDIDATES if p.exists()), None)
if DATA_ROOT is None:
    raise FileNotFoundError(f"Could not find data/fibsem in {DATA_CANDIDATES}")

sys.path.insert(0, str(REPO / "shared/app"))
sys.path.insert(0, str(REPO / "workspaces/yoel/judge-audit"))
import judge_v6 as j6  # noqa: E402

_ZIP = None


def _read_tif(rel_path: str) -> np.ndarray:
    global _ZIP
    p = DATA_ROOT / rel_path
    if p.exists():
        return tifffile.imread(p)
    if _ZIP is None:
        _ZIP = zipfile.ZipFile(DATA_ROOT / "data.zip", "r")
    key = rel_path.replace("\\", "/")
    if key not in _ZIP.namelist():
        alt = key[5:] if key.startswith("data/") else "data/" + key
        if alt in _ZIP.namelist():
            key = alt
    with _ZIP.open(key) as fh:
        return tifffile.imread(io.BytesIO(fh.read()))


def _zscore(v: np.ndarray) -> np.ndarray:
    v = np.asarray(v, dtype=np.float64)
    s = float(v.std())
    return (v - float(v.mean())) / (s + 1e-9) if s > 1e-12 else np.zeros_like(v)


def _pure_core(ms: list[np.ndarray], erode_r: int):
    H, W = ms[0].shape
    L = np.stack([m.ravel() for m in ms], 1).astype(int)
    n_masks = L.shape[1]
    agree = (L == L[:, :1]).all(1)
    disp = ~agree
    ag_2d = agree.reshape(H, W)
    l0 = ms[0]
    bd = np.zeros((H, W), bool)
    bd[1:, :] |= l0[1:, :] != l0[:-1, :]
    bd[:-1, :] |= l0[1:, :] != l0[:-1, :]
    bd[:, 1:] |= l0[:, 1:] != l0[:, :-1]
    bd[:, :-1] |= l0[:, 1:] != l0[:, :-1]
    near = ndi.maximum_filter(bd | (~ag_2d), size=2 * erode_r + 1)
    core = (ag_2d & (~near)).ravel()
    return L, agree, disp, core, n_masks


def _fit_lp(
    F: np.ndarray,
    L: np.ndarray,
    agree: np.ndarray,
    disp: np.ndarray,
    core: np.ndarray,
    n_masks: int,
    student_nu: float | None = None,
    missing_pen: float = -1e9,
):
    """Fit pure-core per-class Gaussian or heavy-tailed Multivariate Student-t."""
    F_disp = F[disp]
    d = F.shape[1]
    min_supermaj = max(2, int(np.ceil(0.75 * n_masks)))
    ll = np.full((len(F_disp), 5), missing_pen, dtype=np.float64)
    for k in range(5):
        p = np.flatnonzero(core & (L[:, 0] == k))
        if len(p) < 20:
            p = np.flatnonzero(agree & (L[:, 0] == k))
        if len(p) < 20:
            p = np.flatnonzero((L == k).sum(1) >= min_supermaj)
        if len(p) < 20:
            continue
        Z = F[p]
        mu = Z.mean(0)
        C = np.atleast_2d(np.cov(Z.T)) + 1e-3 * np.eye(d)
        Ci = np.linalg.inv(C)
        _, logdet = np.linalg.slogdet(C)
        dd = F_disp - mu
        maha = np.maximum(np.einsum("ij,jk,ik->i", dd, Ci, dd), 0.0)
        if student_nu is None:
            ll[:, k] = -0.5 * (maha + logdet)
        else:
            # Multivariate Student-t log density (up to constant independent of class k)
            ll[:, k] = -0.5 * logdet - 0.5 * (student_nu + d) * np.log1p(maha / student_nu)
    lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
    return lp


def _hessian_dark_ridge(img: np.ndarray, sigmas=(1.5, 3.0)) -> np.ndarray:
    """Multi-scale 2D Hessian dark-ridge / crackness response (Fred Mystery 3 & 5)."""
    best = np.zeros_like(img, dtype=np.float32)
    for s in sigmas:
        sm = ndi.gaussian_filter(img, s)
        hyy = ndi.gaussian_filter(sm, 0.5, order=(2, 0))
        hxx = ndi.gaussian_filter(sm, 0.5, order=(0, 2))
        hxy = ndi.gaussian_filter(sm, 0.5, order=(1, 1))
        tr = hxx + hyy
        disc = np.sqrt(np.maximum((hxx - hyy) ** 2 + 4.0 * hxy * hxy, 0.0))
        # Dark tubular line has large positive principal curvature lam1 > 0
        lam1 = 0.5 * (tr + disc)
        resp = np.maximum(lam1, 0.0) * (s * s)
        best = np.maximum(best, resp)
    return np.log1p(best / (float(np.percentile(best, 95)) + 1e-6))


def _structure_tensor_features(img: np.ndarray, sigma_d: float = 1.5, sigma_i: float = 5.0):
    """Gradient magnitude + coherence (anisotropy for parallel lines & curtaining, Mystery 1 & 7)."""
    gy = ndi.gaussian_filter(img, sigma_d, order=(1, 0))
    gx = ndi.gaussian_filter(img, sigma_d, order=(0, 1))
    jxx = ndi.gaussian_filter(gx * gx, sigma_i)
    jyy = ndi.gaussian_filter(gy * gy, sigma_i)
    jxy = ndi.gaussian_filter(gx * gy, sigma_i)
    tr = jxx + jyy
    disc = np.sqrt(np.maximum((jxx - jyy) ** 2 + 4.0 * jxy * jxy, 0.0))
    coherence = disc / (tr + 1e-6)
    gmag = np.hypot(gx, gy)
    return gmag.astype(np.float32), coherence.astype(np.float32)


def _disputed_directional_edge_scores(im1: np.ndarray, ms_raw: list[np.ndarray]):
    """Full-res directional boundary alignment strictly along disputed regions (Fred Mystery 1, 2, 4, 8).

    Returns dict of per-mask scores:
      - vac_lam_edge: gradient alignment on Vacuum (2x) + Lamella (1x) disputed borders (ignores fuzzy Pt!)
      - all_edge: gradient alignment on all disputed borders
      - vac_edge: Vacuum borders only
    """
    gy = ndi.gaussian_filter(im1, 1.5, order=(1, 0))
    gx = ndi.gaussian_filter(im1, 1.5, order=(0, 1))
    gmag = np.hypot(gx, gy)
    # Also include finer scale gradient for razor-sharp boundaries
    gy0 = ndi.gaussian_filter(im1, 0.8, order=(1, 0))
    gx0 = ndi.gaussian_filter(im1, 0.8, order=(0, 1))
    g_comb = 0.5 * gmag + 0.5 * np.hypot(gx0, gy0)

    L = np.stack(ms_raw, 0)
    disp_zone = ndi.maximum_filter((L != L[:1]).any(0), size=9)

    vac_scores, lam_scores, all_scores = [], [], []
    for m in ms_raw:
        # Vertical edges (horizontal normal -> |gy|) and horizontal edges (|gx|)
        ev = (m[1:, :] != m[:-1, :]) & disp_zone[1:, :]
        eh = (m[:, 1:] != m[:, :-1]) & disp_zone[:, 1:]
        # Directional gradient normal to the boundary!
        gv = np.abs(gy[1:, :]) * 0.6 + g_comb[1:, :] * 0.4
        gh = np.abs(gx[:, 1:]) * 0.6 + g_comb[:, 1:] * 0.4

        def _mean_for_cls(cls: int | None) -> float:
            if cls is None:
                mv, mh = ev, eh
            else:
                mv = ev & ((m[1:, :] == cls) | (m[:-1, :] == cls))
                mh = eh & ((m[:, 1:] == cls) | (m[:, :-1] == cls))
            cnt = int(mv.sum() + mh.sum())
            if cnt < 10:
                return np.nan
            return float((gv[mv].sum() + gh[mh].sum()) / cnt)

        vac_scores.append(_mean_for_cls(4))
        lam_scores.append(_mean_for_cls(2))
        all_scores.append(_mean_for_cls(None))

    def _clean(arr):
        a = np.array(arr, dtype=np.float64)
        if np.isnan(a).all():
            return np.zeros_like(a)
        med = float(np.nanmedian(a))
        return np.where(np.isnan(a), med, a)

    vs, ls, als = _clean(vac_scores), _clean(lam_scores), _clean(all_scores)
    return {
        "vac_edge": vs,
        "vac_lam_edge": 1.5 * _zscore(vs) + 1.0 * _zscore(ls),
        "all_edge": als,
    }


def _vacuum_uniformity_and_pt_straightness(im1: np.ndarray, ms_raw: list[np.ndarray]):
    """Mystery 9 (vacuum should be one uniform intensity) + Mystery 4 (Pt-lamella interface is straight)."""
    gy, gx = np.gradient(ndi.gaussian_filter(im1, 1.5))
    gmag = np.hypot(gy, gx)
    vac_unif, pt_straight = [], []
    for m in ms_raw:
        vm = m == 4
        if vm.sum() > 50:
            # Penalize internal brightness variance + internal gradient inside vacuum
            vac_unif.append(-(float(im1[vm].std()) + 0.5 * float(gmag[vm].mean())))
        else:
            vac_unif.append(0.0)
        # Pt-Lamella boundary length relative to horizontal span (1.0 = perfectly straight, >1 = jagged!)
        pv = ((m[1:, :] == 1) & (m[:-1, :] == 2)) | ((m[1:, :] == 2) & (m[:-1, :] == 1))
        ph = ((m[:, 1:] == 1) & (m[:, :-1] == 2)) | ((m[:, 1:] == 2) & (m[:, :-1] == 1))
        perim = float(pv.sum() + ph.sum())
        cols = (pv.any(axis=0)).sum()
        ratio = perim / max(float(cols), 20.0)
        pt_straight.append(-ratio)
    return np.array(vac_unif, dtype=np.float64), np.array(pt_straight, dtype=np.float64)


def _local_ring_lp(img_iqr: np.ndarray, L: np.ndarray, agree: np.ndarray, disp: np.ndarray, core: np.ndarray, n_masks: int):
    """Compare each disputed connected component against pure-core pixels in an annular ring around it (Mystery 5)."""
    H, W = img_iqr.shape
    disp_2d = disp.reshape(H, W)
    core_2d = core.reshape(H, W)
    ag_2d = agree.reshape(H, W)
    l0 = L[:, 0].reshape(H, W)
    f1 = ndi.gaussian_filter(img_iqr, 1.5).astype(np.float64)
    min_supermaj = max(2, int(np.ceil(0.75 * n_masks)))

    # Global fallback stats per class
    g_stats = {}
    for k in range(5):
        mk = core_2d & (l0 == k)
        if mk.sum() < 20:
            mk = ag_2d & (l0 == k)
        if mk.sum() < 20:
            mk = ((L == k).sum(1) >= min_supermaj).reshape(H, W)
        if mk.sum() >= 20:
            g_stats[k] = (float(f1[mk].mean()), float(f1[mk].var()) + 0.015)

    # Downsample 4x for fast local Gaussian-weighted ring stats (sigma=28 half-res px = ~56 full-res px)
    s = 4
    f_s = f1[::s, ::s]
    sig = 7.0
    mu_maps, var_maps = {}, {}
    for k, (gmu, gvar) in g_stats.items():
        mk = (core_2d & (l0 == k))[::s, ::s].astype(np.float64)
        wl = ndi.gaussian_filter(mk, sig, mode="nearest")
        s1 = ndi.gaussian_filter(mk * f_s, sig, mode="nearest")
        s2 = ndi.gaussian_filter(mk * f_s * f_s, sig, mode="nearest")
        pw = 0.03
        mu_l = (s1 + pw * gmu) / (wl + pw)
        ex2 = (s2 + pw * (gvar + gmu * gmu)) / (wl + pw)
        va_l = np.maximum(ex2 - mu_l * mu_l, 0.015)
        mu_maps[k] = np.repeat(np.repeat(mu_l, s, axis=0), s, axis=1)[:H, :W][disp_2d]
        var_maps[k] = np.repeat(np.repeat(va_l, s, axis=0), s, axis=1)[:H, :W][disp_2d]

    x = f1[disp_2d]
    ll = np.full((len(x), 5), -15.0, dtype=np.float64)
    for k in g_stats:
        ll[:, k] = -0.5 * ((x - mu_maps[k]) ** 2 / var_maps[k] + np.log(var_maps[k]))
    return ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)


def _grabcut_cost(img_iqr: np.ndarray, ms: list[np.ndarray], class_weights=None, skip_cracks: bool = True):
    dv = (img_iqr[1:, :] - img_iqr[:-1, :]) ** 2
    dh = (img_iqr[:, 1:] - img_iqr[:, :-1]) ** 2
    beta = float(2.0 * max(np.mean(np.concatenate([dv.ravel(), dh.ravel()])), 1e-6))
    wv = np.exp(-dv / beta)
    wh = np.exp(-dh / beta)
    out = []
    for m in ms:
        mv = m[1:, :] != m[:-1, :]
        mh = m[:, 1:] != m[:, :-1]
        if skip_cracks:
            mv = mv & (m[1:, :] != 3) & (m[:-1, :] != 3)
            mh = mh & (m[:, 1:] != 3) & (m[:, :-1] != 3)
        if class_weights is None:
            c = float(wv[mv].sum() + wh[mh].sum())
        else:
            cw = np.asarray(class_weights, dtype=np.float64)
            c = float((wv * np.maximum(cw[m[1:, :]], cw[m[:-1, :]]))[mv].sum() + (wh * np.maximum(cw[m[:, 1:]], cw[m[:, :-1]]))[mh].sum())
        out.append(c)
    return np.array(out, dtype=np.float64)


def _dark_crack_bonus(img_iqr: np.ndarray, ms: list[np.ndarray], disp_2d: np.ndarray) -> np.ndarray:
    """Mystery 3 & 9: reward cracks that actually sit on dark ridge/intensity inside lamella, penalize bright fake cracks."""
    ridge = _hessian_dark_ridge(img_iqr, sigmas=(1.0, 2.0))
    # Pure lamella median brightness
    lam_med = float(np.median(img_iqr[ms[0] == 2])) if (ms[0] == 2).any() else 0.0
    # Dark & ridge-like score (>0 = genuine crack-like pixel, <0 = bright non-crack pixel)
    crack_like = (lam_med - img_iqr) + 0.5 * ridge - 0.6
    cd = crack_like[disp_2d]
    return np.array([float(cd[m[disp_2d] == 3].sum()) for m in ms], dtype=np.float64)


def evaluate_one_image(args):
    iid, row, krow, cl, bits = args
    raw = _read_tif(row["image"])
    if raw.ndim == 3:
        raw = raw[..., 0]
    slots = ["A", "B", "C", "D"]
    roles = [krow[s] for s in slots]
    p_idx = roles.index("proofread")
    ms_raw = [_read_tif(row[f"label_{s}"]) for s in slots]

    # One-piece lamella rule (shared across all methods)
    shares = [j6.checks.loose(m, 2) for m in ms_raw]
    sp = [s > j6.ONE_PIECE for s in shares]
    behind = [s and not all(sp) for s in sp]

    def apply_1pc(scores: np.ndarray) -> np.ndarray:
        eff = np.asarray(scores, dtype=np.float64).copy()
        span = max(float(eff.max() - eff.min()), 1.0)
        for i, b in enumerate(behind):
            if b:
                eff[i] -= 10.0 * span + 1e6
        return eff

    # --- HALF-RES (Judge v6 base + robustifications) ---
    img2, ms2, _, _ = j6._prepare(raw, ms_raw, down=2, binary=False, iqr_norm=True)
    e_v6, _, disp2_2d, _ = j6._energy_v6(img2, ms2, erode_r=3)
    L2, ag2, disp2, core2, n = _pure_core(ms2, erode_r=3)
    L2_disp = L2[disp2]
    idx2 = np.arange(len(L2_disp))
    bd2 = np.array([j6._proper_border_2d(m) for m in ms2], dtype=np.float64)

    m1 = ndi.gaussian_filter(img2, 1.0)
    m3 = ndi.gaussian_filter(img2, 3.0)
    m8 = ndi.gaussian_filter(img2, 8.0)
    sd1 = np.sqrt(np.maximum(ndi.gaussian_filter(img2 * img2, 1.0) - m1 * m1, 0.0))
    sd3 = np.sqrt(np.maximum(ndi.gaussian_filter(img2 * img2, 3.0) - m3 * m3, 0.0))

    F2_base = np.stack([m3, m8, np.log(sd3 + 1e-3)], -1).reshape(-1, 3).astype(np.float64)
    F2_base = (F2_base - F2_base.mean(0)) / (F2_base.std(0) + 1e-6)
    F2_fine = np.stack([m1, m3, m8, np.log(sd1 + 1e-3), np.log(sd3 + 1e-3)], -1).reshape(-1, 5).astype(np.float64)
    F2_fine = (F2_fine - F2_fine.mean(0)) / (F2_fine.std(0) + 1e-6)

    lp2_bcrk = _fit_lp(F2_base, L2, ag2, disp2, core2, n, student_nu=None, missing_pen=-15.0)
    lp2_t3 = _fit_lp(F2_base, L2, ag2, disp2, core2, n, student_nu=3.0, missing_pen=-15.0)
    lp2_t5 = _fit_lp(F2_base, L2, ag2, disp2, core2, n, student_nu=5.0, missing_pen=-15.0)
    lp2_fine_t5 = _fit_lp(F2_fine, L2, ag2, disp2, core2, n, student_nu=5.0, missing_pen=-15.0)
    lp2_fine_g = _fit_lp(F2_fine, L2, ag2, disp2, core2, n, student_nu=None, missing_pen=-15.0)
    lp2_ring = _local_ring_lp(img2, L2, ag2, disp2, core2, n)

    s_bcrk = np.array([float(lp2_bcrk[idx2, L2_disp[:, a]].sum()) for a in range(n)]) - bd2
    s_t3 = np.array([float(lp2_t3[idx2, L2_disp[:, a]].sum()) for a in range(n)]) - bd2
    s_t5 = np.array([float(lp2_t5[idx2, L2_disp[:, a]].sum()) for a in range(n)]) - bd2
    s_fine_t5 = np.array([float(lp2_fine_t5[idx2, L2_disp[:, a]].sum()) for a in range(n)]) - bd2
    s_fine_g = np.array([float(lp2_fine_g[idx2, L2_disp[:, a]].sum()) for a in range(n)]) - bd2
    s_ring = np.array([float(lp2_ring[idx2, L2_disp[:, a]].sum()) for a in range(n)])

    gc2_cw = _grabcut_cost(img2, ms2, class_weights=[1.0, 0.4, 1.3, 0.0, 2.0], skip_cracks=True)
    crk_bonus = _dark_crack_bonus(img2, ms2, disp2_2d)

    # --- FULL-RES (1536x1024): multi-scale + Hessian dark-ridge + structure tensor + disputed edges ---
    img1, ms1, _, _ = j6._prepare(raw, ms_raw, down=1, binary=False, iqr_norm=True)
    im1_01 = raw.astype(np.float32)
    lo, hi = np.percentile(im1_01, [1.0, 99.0])
    im1_01 = np.clip((im1_01 - lo) / (hi - lo + 1e-6), 0.0, 1.0)

    L1, ag1, disp1, core1, _ = _pure_core(ms1, erode_r=6)
    L1_disp = L1[disp1]
    idx1 = np.arange(len(L1_disp))
    bd1 = np.array([j6._proper_border_2d(m) for m in ms1], dtype=np.float64)

    f1_1 = ndi.gaussian_filter(img1, 1.5)
    f1_5 = ndi.gaussian_filter(img1, 5.0)
    f1_14 = ndi.gaussian_filter(img1, 14.0)
    sd1_2 = np.sqrt(np.maximum(ndi.gaussian_filter(img1 * img1, 2.5) - ndi.gaussian_filter(img1, 2.5) ** 2, 0.0))
    sd1_6 = np.sqrt(np.maximum(ndi.gaussian_filter(img1 * img1, 6.0) - ndi.gaussian_filter(img1, 6.0) ** 2, 0.0))
    hess = _hessian_dark_ridge(img1, sigmas=(1.5, 3.0))
    gmag, coh = _structure_tensor_features(img1, sigma_d=1.5, sigma_i=5.0)

    F1_ms = np.stack([f1_1, f1_5, f1_14, np.log(sd1_2 + 1e-3), np.log(sd1_6 + 1e-3), hess], -1).reshape(-1, 6).astype(np.float64)
    F1_ms = (F1_ms - F1_ms.mean(0)) / (F1_ms.std(0) + 1e-6)
    F1_rich = np.stack([f1_1, f1_5, f1_14, np.log(sd1_2 + 1e-3), hess, np.log(gmag + 1e-3), coh], -1).reshape(-1, 7).astype(np.float64)
    F1_rich = (F1_rich - F1_rich.mean(0)) / (F1_rich.std(0) + 1e-6)

    lp1_ms = _fit_lp(F1_ms, L1, ag1, disp1, core1, n, student_nu=5.0, missing_pen=-15.0)
    lp1_rich = _fit_lp(F1_rich, L1, ag1, disp1, core1, n, student_nu=5.0, missing_pen=-15.0)
    s1_ms = np.array([float(lp1_ms[idx1, L1_disp[:, a]].sum()) for a in range(n)]) - bd1
    s1_rich = np.array([float(lp1_rich[idx1, L1_disp[:, a]].sum()) for a in range(n)]) - bd1

    edges = _disputed_directional_edge_scores(im1_01, ms_raw)
    vac_unif, pt_str = _vacuum_uniformity_and_pt_straightness(im1_01, ms_raw)

    # All candidate scores (after 1pc)
    # Note: z-score fusions combine ONLY among non-behind masks? Using full 4-mask z-score before apply_1pc is clean & permutation-invariant.
    methods = {
        "00_base_v6": e_v6,
        "01_bounded_crack": s_bcrk,
        "02_student_t_nu3": s_t3,
        "03_student_t_nu5": s_t5,
        "04a_fine_scale_g": s_fine_g,
        "04b_fine_scale_t5": s_fine_t5,
        "05_fullres_ms_hess": s1_ms,
        "06_fullres_rich_coh": s1_rich,
        "07_v6_plus_vac_lam_edge": _zscore(e_v6) + 0.35 * _zscore(edges["vac_lam_edge"]),
        "08_v6_plus_all_edge": _zscore(e_v6) + 0.35 * _zscore(edges["all_edge"]),
        "09_t5_plus_vac_lam_edge": _zscore(s_t5) + 0.35 * _zscore(edges["vac_lam_edge"]),
        "10_t5_plus_unif_pt": _zscore(s_t5) + 0.25 * _zscore(vac_unif) + 0.20 * _zscore(pt_str),
        "11_t5_plus_local_ring": _zscore(s_t5) + 0.35 * _zscore(s_ring),
        "12_t5_plus_grabcut_z": _zscore(s_t5) - 0.35 * _zscore(gc2_cw),
        "13_t5_fine_edge_crk": _zscore(s_fine_t5) + 0.35 * _zscore(edges["vac_lam_edge"]) + 0.15 * _zscore(crk_bonus),
        "14_fullres_edge_ring": _zscore(s1_ms) + 0.35 * _zscore(edges["vac_lam_edge"]) + 0.25 * _zscore(s_ring),
    }

    out = {"id": iid, "cluster": cl, "bits": bits, "p_idx": p_idx, "roles": roles}
    for k, sc in methods.items():
        eff = apply_1pc(sc)
        out[k] = int(np.argmax(eff) == p_idx)
    return out


def summarize(records: list[dict], methods: list[str], label: str, fred8: set[str]):
    seqs = sorted({r["cluster"] for r in records})
    seqs8 = sorted({r["cluster"] for r in records if r["bits"] == 8})
    seqs16 = sorted({r["cluster"] for r in records if r["bits"] == 16})

    def seq_acc(m, slist):
        return float(np.mean([np.mean([r[m] for r in records if r["cluster"] == s]) for s in slist]))

    lines = [
        f"=== {label} (n={len(records)} imgs, {len(seqs)} seqs; 8-bit={len(seqs8)} seqs, 16-bit={len(seqs16)} seqs) ===",
        f"{'Method':25s} | {'All Img':>7s} | {'All Seq':>7s} | {'8b Seq':>7s} | {'16b Seq':>7s} | {'Fred8':>5s} | {'Fix/Brk':>7s}",
        "-" * 86,
    ]
    rows = []
    for m in methods:
        ai = float(np.mean([r[m] for r in records]))
        asq = seq_acc(m, seqs)
        s8 = seq_acc(m, seqs8) if seqs8 else float("nan")
        s16 = seq_acc(m, seqs16) if seqs16 else float("nan")
        f8 = sum(r[m] for r in records if r["id"] in fred8)
        fix = sum(1 for r in records if r[m] and not r["00_base_v6"])
        brk = sum(1 for r in records if not r[m] and r["00_base_v6"])
        rows.append((asq, ai, m, s8, s16, f8, fix, brk))
    rows.sort(reverse=True)
    for asq, ai, m, s8, s16, f8, fix, brk in rows:
        f8_str = f"{f8:2d}/8 " if any(r["id"] in fred8 for r in records) else "  -   "
        lines.append(f"{m:25s} | {100*ai:6.1f}% | {100*asq:6.1f}% | {100*s8:6.1f}% | {100*s16:6.1f}% | {f8_str} | +{fix:2d}/-{brk:2d}")
    return "\n".join(lines), rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", type=str, default=str(HERE / "out_fullres"))
    ap.add_argument("--smoke", action="store_true", help="Run 2 look images locally to verify code & RAM")
    args = ap.parse_args()

    t0 = time.time()
    half_map = {r["sequence"]: r["half"] for r in csv.DictReader(open(REPO / "workspaces/fred/failures/split.csv"))}
    split_file = json.loads((REPO / "shared/splits/lamella_split.json").read_text(encoding="utf-8"))
    holdout_set = set(split_file["holdout"])
    seq_of = {iid: c["cluster_id"] for c in split_file["clusters"] for iid in c["ids"]}
    bits_of = {iid: c["bits"] for c in split_file["clusters"] for iid in c["ids"]}

    look_ids = sorted(iid for iid in split_file["dev"] if half_map.get(seq_of[iid]) == "look")
    check_ids = sorted(iid for iid in split_file["dev"] if half_map.get(seq_of[iid]) == "check")
    assert len(look_ids) == 65 and len(check_ids) == 67 and not (set(look_ids + check_ids) & holdout_set)

    data_rows = {r["image_id"]: r for r in csv.DictReader(open(DATA_ROOT / "data.csv"))}
    key_rows = {r["image_id"]: r for r in csv.DictReader(open(DATA_ROOT / "key.csv"))}
    fred8 = {"img_0022", "img_0061", "img_0066", "img_0010", "img_0097", "img_0043", "img_0018", "img_0140"}

    if args.smoke:
        jobs = [(i, data_rows[i], key_rows[i], seq_of[i], bits_of[i]) for i in ["img_0022", "img_0140"]]
        recs = [evaluate_one_image(j) for j in jobs]
        methods = [k for k in recs[0] if k not in ("id", "cluster", "bits", "p_idx", "roles")]
        txt, _ = summarize(recs, methods, "SMOKE (2 look imgs)", fred8)
        print(txt)
        print(f"Smoke OK in {time.time() - t0:.1f}s!")
        return

    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    # PHASE 1: LOOK HALF ONLY (65 images, 21 sequences)
    look_jobs = [(i, data_rows[i], key_rows[i], seq_of[i], bits_of[i]) for i in look_ids]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        look_recs = list(pool.map(evaluate_one_image, look_jobs))
    methods = [k for k in look_recs[0] if k not in ("id", "cluster", "bits", "p_idx", "roles")]
    look_txt, look_ranked = summarize(look_recs, methods, "PHASE 1: LOOK HALF", fred8)
    print(look_txt, flush=True)

    # PHASE 2 (PRE-REGISTERED): Pick at most top 2 non-baseline methods that beat v6 by >= +1.5% seq on look
    base_seq = next(r[0] for r in look_ranked if r[2] == "00_base_v6")
    winners = [r[2] for r in look_ranked if r[2] != "00_base_v6" and r[0] >= base_seq + 0.015][:2]
    report_parts = [look_txt]

    if winners:
        print(f"\nPre-registered winners advancing to locked CHECK half: {winners}", flush=True)
        check_jobs = [(i, data_rows[i], key_rows[i], seq_of[i], bits_of[i]) for i in check_ids]
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            check_recs = list(pool.map(evaluate_one_image, check_jobs))
        keep_m = ["00_base_v6"] + winners
        check_txt, _ = summarize(check_recs, keep_m, "PHASE 2: LOCKED CHECK HALF (1-shot)", set())
        all_txt, _ = summarize(look_recs + check_recs, keep_m, "COMBINED 132 DEV (look + check)", fred8)
        print("\n" + check_txt, flush=True)
        print("\n" + all_txt, flush=True)
        report_parts.extend(["", check_txt, "", all_txt])
        (out_dir / "check_results.json").write_text(json.dumps(check_recs, indent=2), encoding="utf-8")
    else:
        msg = f"\nNo method beat Judge v6 by >= +1.5 pts/seq on look (base={100*base_seq:.1f}%). CHECK half stays 100% untouched!"
        print(msg, flush=True)
        report_parts.append(msg)

    (out_dir / "look_results.json").write_text(json.dumps(look_recs, indent=2), encoding="utf-8")
    (out_dir / "report.md").write_text("\n".join(report_parts) + f"\n\nRuntime: {time.time() - t0:.1f}s\n", encoding="utf-8")
    print(f"\nSaved report to {out_dir / 'report.md'} ({time.time() - t0:.1f}s)")


if __name__ == "__main__":
    main()
