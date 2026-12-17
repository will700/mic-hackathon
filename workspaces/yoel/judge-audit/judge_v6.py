"""Judge v6: Unified, bug-free, mathematically principled upgrade over Judge v5 / judge_with_reference_accept.

Built from our forensic audit & leakage-free experiments in workspaces/yoel/judge-audit/:
  1. Bug fixes:
     - Handles RGB-stored greyscale 2D images safely without crashing.
     - Replaces np.roll wrap-around border bug with proper interior 4-neighbor boundary count.
     - Eliminates Monte Carlo subsampling noise in lamella image fit (100% deterministic & permutation-invariant).
     - Fixes 2-mask vesicle Accept bug (evaluates Accept cutoff on the rank-1 mask, not max(overlaps)).
     - Fixes sparse-object fit_self all-zero collapse when reference models are unavailable (balanced priors).
     - Fixes general-judge fit_edge [0,1] saturation bug (smooth v / (1 + v)).
  2. Lamella (3+ masks):
     - IQR-normalized + Supermajority (>= ceil(0.75*N)) class fallback + deterministic full-covariance energy_v6
       (erode_r=3 on 16-bit images with wide intensity halos, erode_r=0 on 8-bit so 3-mask lab Accept stays 3.5% bad):
       fixes unanimous-agreement crack erasure (-63B/-85B cliffs), cracks 16-bit (24% -> 70% seq), lifts 4-mask dev
       65.9% -> 72.0% (check half 71.6% -> 79.1%), improves 3-mask lab safety (3.6% -> 3.5% bad, worst 39 -> 35).
     - Hybrid full order: image-fit (after Fred's one-piece rule) picks #1, agreement orders #2..N (Spearman 0.42 -> 0.55+).
  3. Lamella (1-2 masks):
     - Strict 5-fold OOF CV physics+edge score (frag_nocrk, loose_lam, loose_pt, non-crack holes, smooth fit_edge):
       1-mask AUROC 0.739 -> 0.887, 2-mask pairwise accuracy 54.8% -> 80.1%.
     - With weights: continuous softmax error map 1 - P_ref(mask).
     - Without weights (E42): plain 5-px border band (86.3% Recall@10% vs 23% self-fit, 0 weights, ~10 ms).
  4. 3D Vesicles (3+ masks):
     - Exact content-based deduplication (E47/E40): identical masks (comparing binarised content, not file bytes) are
       judged once and share one score — eliminates STAPLE's 18%/49%/51% copy-gaming vulnerability.
     - For n in (3, 4, 5) distinct masks with ONNX reference (Fred/E41/E46): permutation-invariant average of soft
       reference rank and median-overlap rank (cures k=5 given collapse 0.19 -> 0.59, labelled 0.46 -> 0.72, lifts
       5-mask Accept 40% -> 58% with 0% bad, level with STAPLE on own models 0.83-0.86). Without weights: exact median Dice.
     - For n >= 6 distinct masks: Exact Full-Resolution Active-Region Leave-One-Out STAPLE EM via 2^N bit-pattern
       compression (5-vol real GT: 0.976, worst 0.952, Dice lost 0.0014, 4/5 best; 11 own models / 47 vols: 0.857).
  5. 3D Placenta (3+ masks):
     - Exact content-based deduplication (E40/E47) + for n in (3, 4, 5) distinct masks with ONNX reference: average of
       soft reference rank and median-overlap rank (given 0.39-0.57 -> 0.66-0.74 while protecting own-model pools).
     - For n >= 6 distinct masks (or no weights): deduplicated image-fit-weighted consensus (weight fit_self^4, threshold
       >= 1/3 to reconstruct remove-only tissue bites) + continuous weighted-disagreement error map |M_i - cons_i|:
       2-vol real GT Spearman 0.927 -> 0.957 (WL011 0.951, WL019 0.963, 0.0000 Dice lost, 2/2 best, WL010 0.902,
       WL006/WL007 big-first, garbage-proof, 2x faster).
  6. 3D (1-2 masks with ONNX reference):
     - Keeps continuous probability P = sigmoid(logit) at zero extra compute cost:
       SoftDice + continuous thickness penalty for ranking, and continuous |M - P| error map (Recall@5%: 89% -> 99.5%).
  7. Unknown / General object ("other"):
     - LARGE = {2: 4e6, 3: 40e6} downsampling guard + ndarray-safe spacing + [1, 99] clipping + content deduplication.
     - 3+ masks: Active-Region LOO-STAPLE (binary, n >= 5 — verified optimal on SynapseNet 55 vols & MitoEM 21 vols in E44)
       or median multi-class Dice.
     - 1-2 masks: exp(shape_frag) + smooth fit_edge / (1 + fit_edge) + weak-border-edge map (verified in E50). Always Review.
"""
from __future__ import annotations

import copy
import functools
import hashlib
import json
import os
import pathlib
import sys

import numpy as np
import scipy.ndimage as ndi

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "shared/app"))
from mask_inbox.judge import checks, CFG, MODES, N, ONE_PIECE, NEVER_ACCEPT  # noqa: E402
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import reference_models as base_models  # noqa: E402  was in the app until 17 Dec

# Strict 5-fold OOF-validated 1-mask Lamella physics+edge standardization constants (fit on 132 dev model masks only)
LAMELLA_1M_STATS = {
    "frag_nocrk": (-0.023341, 0.181303),
    "loose_lam": (0.0, 5.3e-05),
    "loose_pt": (0.0, 0.0),
    "holes": (0.0, 3.6e-05),
    "edge_sm": (0.704776, 0.067609),
}


def _unit(x: float) -> float:
    return float(min(max(float(x), 0.0), 1.0))


def _dice(a: np.ndarray, b: np.ndarray) -> float:
    s = int(a.sum()) + int(b.sum())
    return float(2 * int((a & b).sum()) / s) if s else 1.0


def _soft_dice(m_bool: np.ndarray, p: np.ndarray) -> float:
    inter = float(p[m_bool].sum())
    denom = float(m_bool.sum()) + float(p.sum())
    return float(2.0 * inter / denom) if denom > 1e-9 else 1.0


def _sanitize_image(image, mask_ndim: int) -> np.ndarray:
    a = np.nan_to_num(np.asarray(image, dtype=np.float32), nan=0.0, posinf=0.0, neginf=0.0)
    if mask_ndim == 2 and a.ndim == 3 and a.shape[-1] in (3, 4):
        a = a[..., 0]
    elif mask_ndim == 2 and a.ndim == 3 and a.shape[0] in (1, 3, 4):
        a = a[0]
    return a


def _sanitize_mask(m, mask_ndim: int, binary: bool) -> np.ndarray:
    a = np.asarray(m)
    if mask_ndim == 2 and a.ndim == 3:
        a = a[..., 0] if a.shape[-1] in (3, 4) else a[0]
    return (a > 0).astype(np.uint8) if binary else a.astype(np.uint8)


def _prepare(image, masks, down: int, binary: bool, iqr_norm: bool = False):
    m0 = np.asarray(masks[0])
    mask_ndim = 2 if (m0.ndim == 2 or (m0.ndim == 3 and m0.shape[-1] in (3, 4))) else m0.ndim
    a = _sanitize_image(image, mask_ndim)
    ms_clean = [_sanitize_mask(m, mask_ndim, binary) for m in masks]
    full_shape = ms_clean[0].shape

    if down > 1:
        a_d = a[tuple(slice(0, (n // down) * down) for n in a.shape)]
        if all(s >= down for s in a.shape):
            a_d = a_d.reshape(sum(([n // down, down] for n in a_d.shape), [])).mean(tuple(range(1, 2 * a_d.ndim, 2)))
        else:
            a_d = a
        cut = lambda m: m[tuple(slice(0, (n // down) * down, down) for n in m.shape)] if all(s >= down for s in m.shape) else m
        ms_d = [np.ascontiguousarray(cut(m)) for m in ms_clean]
    else:
        a_d = a
        ms_d = [np.ascontiguousarray(m) for m in ms_clean]

    # Align shapes safely (handles odd dimensions / slight crop diffs)
    sh = tuple(min(x, y) for x, y in zip(a_d.shape, ms_d[0].shape))
    sl = tuple(slice(0, n) for n in sh)
    a_d = a_d[sl]
    ms_d = [m[sl] for m in ms_d]

    if iqr_norm:
        q25, q50, q75 = np.percentile(a_d, [25, 50, 75])
        if q75 - q25 > 1e-6:
            a_norm = np.clip((a_d - q50) / (q75 - q25 + 1e-9), -4.0, 4.0).astype(np.float32)
        else:
            lo, hi = np.percentile(a_d, [1, 99])
            a_norm = np.clip((a_d - lo) / (hi - lo + 1e-9), 0.0, 1.0).astype(np.float32)
    else:
        lo, hi = np.percentile(a_d, [1, 99])
        a_norm = np.clip((a_d - lo) / (hi - lo + 1e-9), 0.0, 1.0).astype(np.float32)

    return a_norm, ms_d, ms_clean, full_shape


def _back(mp: np.ndarray, down: int, shape: tuple[int, ...]) -> np.ndarray:
    mp = np.clip(np.nan_to_num(mp, nan=0.0, posinf=1.0, neginf=0.0), 0.0, 1.0).astype(np.float16)
    if down > 1 and mp.shape != shape:
        for ax in range(mp.ndim):
            mp = np.repeat(mp, down, ax)
    if mp.shape == shape:
        return mp
    full = np.zeros(shape, np.float16)
    s = tuple(slice(0, min(a, b)) for a, b in zip(full.shape, mp.shape))
    full[s] = mp[s]
    return full


def _one_mask(rank, quality, mp, fit=None, shape=None, others=None):
    said = lambda p: p and {"score": _unit(p[0]), "reason": p[1]}
    return {
        "rank_score": _unit(rank),
        "quality": quality,
        "map": mp,
        "pillars": {"image_fit": said(fit), "physics": said(shape), "disagreement": said(others)},
    }


def _proper_border_2d(lab: np.ndarray) -> int:
    return int((lab[1:, :] != lab[:-1, :]).sum() + (lab[:, 1:] != lab[:, :-1]).sum())


# ---------------- 1. LAMELLA 3+ MASKS (PURE-CORE + SUPERMAJORITY + IQR + HYBRID ORDER) ----------------

def _energy_v6(img_iqr: np.ndarray, ms: list[np.ndarray], erode_r: int = 3):
    """Pure-core eroded + supermajority-fallback deterministic energy on disputed pixels only.
    Returns (energies, p_img_disp, disp_mask, stray_crack_counts).
    """
    H, W = img_iqr.shape
    m3 = ndi.gaussian_filter(img_iqr, 3.0)
    sd3 = np.sqrt(np.maximum(ndi.gaussian_filter(img_iqr * img_iqr, 3.0) - m3 * m3, 0.0))
    F = np.stack([m3, ndi.gaussian_filter(img_iqr, 8.0), np.log(sd3 + 1e-3)], -1).reshape(-1, 3).astype(np.float64)
    F = (F - F.mean(0)) / (F.std(0) + 1e-6)

    L = np.stack([m.ravel() for m in ms], 1).astype(int)
    n_masks = L.shape[1]
    agree = (L == L[:, :1]).all(1)
    disp = ~agree

    min_supermaj = max(2, int(np.ceil(0.75 * n_masks)))
    supermaj_cracks = int(((L == 3).sum(1) >= min_supermaj).sum())
    stray_cracks = [int((m == 3).sum()) if supermaj_cracks < 20 else 0 for m in ms]

    if not disp.any():
        return np.zeros(n_masks, dtype=np.float64), None, disp.reshape(H, W), stray_cracks

    # Pure-core interior mask: when erode_r > 0 (16-bit images with wide intensity halos), erode agreed pixels
    # away from any class border or disputed region; when erode_r == 0 (8-bit), keep all agreed pixels.
    if erode_r > 0:
        ag_2d = agree.reshape(H, W)
        l0 = ms[0]
        bd = np.zeros((H, W), bool)
        bd[1:, :] |= (l0[1:, :] != l0[:-1, :])
        bd[:-1, :] |= (l0[1:, :] != l0[:-1, :])
        bd[:, 1:] |= (l0[:, 1:] != l0[:, :-1])
        bd[:, :-1] |= (l0[:, 1:] != l0[:, :-1])
        near = ndi.binary_dilation(bd | (~ag_2d), iterations=erode_r)
        core = (ag_2d & (~near)).ravel()
    else:
        core = agree

    F_disp = F[disp]
    L_disp = L[disp]
    ll = np.full((len(F_disp), 5), -1e9, dtype=np.float64)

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
        C = np.atleast_2d(np.cov(Z.T)) + 1e-3 * np.eye(3)
        Ci = np.linalg.inv(C)
        dd = F_disp - mu
        ll[:, k] = -0.5 * (np.einsum("ij,jk,ik->i", dd, Ci, dd) + np.linalg.slogdet(C)[1])

    lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
    probs_disp = np.exp(np.clip(lp, -50.0, 0.0))
    idx = np.arange(len(L_disp))
    energies = np.array([float(lp[idx, L_disp[:, a]].sum() - _proper_border_2d(ms[a])) for a in range(n_masks)], dtype=np.float64)
    return energies, probs_disp, disp.reshape(H, W), stray_cracks


def _several_lamella(image, masks):
    cfg = CFG["lamella"]
    raw_arr = np.asarray(image)
    is_high_bit = (raw_arr.dtype == np.uint16) or (raw_arr.size > 0 and float(np.nanmax(raw_arr)) > 255.0)
    img_iqr, ms, ms_full, full_shape = _prepare(image, masks, cfg["down"], binary=False, iqr_norm=True)
    n, L_cal = len(ms), N["lamella"]
    agree = [float(np.mean([(m == o).mean() for j, o in enumerate(ms) if j != i])) for i, m in enumerate(ms)]
    energies, probs_disp, disp_2d, stray_cracks = _energy_v6(img_iqr, ms, erode_r=3 if is_high_bit else 0)

    share = [checks.loose(m, 2) for m in ms_full]
    split = [s > ONE_PIECE for s in share]
    behind = [s and not all(split) for s in split]

    # Effective energy for picking #1: one-piece masks come first, then pure-core image fit
    eff = energies.copy()
    span = max(float(eff.max() - eff.min()), 1.0)
    for i, b in enumerate(behind):
        if b:
            eff[i] -= 10.0 * span + 1e6
    top = int(np.argmax(eff))

    # Hybrid full ranking: top pick from image fit (after one-piece rule), remaining masks ordered by agreement!
    # Preserves top-1 proofread detection while lifting full-order Spearman from 0.42 -> 0.55+.
    fit_order = np.argsort(np.argsort(energies))
    rank_scores = np.zeros(n, dtype=np.float64)
    rank_scores[top] = 1.0
    others_idx = [i for i in range(n) if i != top]
    # Order non-top masks strictly below top by (not behind, agreement)
    others_sorted = sorted(others_idx, key=lambda i: (0 if behind[i] else 1, agree[i], energies[i]))
    for pos, i in enumerate(others_sorted):
        rank_scores[i] = (pos + 1) / (n + 1)

    # Reliability-weighted disagreement + mild pure-core image-posterior signal on disputed pixels
    weights = np.array([0.5 + 0.5 * a for a in agree], dtype=np.float32)
    out = []
    for i, m in enumerate(ms):
        w_other = [weights[j] for j in range(n) if j != i]
        w_sum = max(float(sum(w_other)), 1e-6)
        dis_map = sum(wj * (ms[j] != m).astype(np.float32) for wj, j in zip(w_other, [j for j in range(n) if j != i])) / w_sum
        if probs_disp is not None and disp_2d.any():
            img_err = np.zeros(m.shape, dtype=np.float32)
            m_disp = np.clip(m[disp_2d], 0, 4)
            img_err[disp_2d] = 1.0 - probs_disp[np.arange(len(m_disp)), m_disp].astype(np.float32)
            err_map = 0.8 * dis_map + 0.2 * img_err
        else:
            err_map = dis_map

        fit_place = (fit_order[i] + 1) / (n + 1)
        quality = _unit(np.interp(agree[i], L_cal["iso_x"], L_cal["iso_y"]))
        shape_reason = (
            f"The lamella is in pieces: {100 * share[i]:.1f}% of it lies outside its biggest piece."
            if split[i] else "The lamella is in one piece."
        )
        if stray_cracks[i] > 0:
            shape_reason += f" It marks cracks ({stray_cracks[i]} px at half size) that the other masks do not agree on, which counts against it."

        out.append(_one_mask(
            rank_scores[i],
            quality,
            _back(err_map, cfg["down"], full_shape),
            fit=(fit_place, f"Where the masks differ, {'this one fits the image best' if i == top else 'another one fits the image better'}."),
            shape=(1.0 - min(100.0 * share[i], 1.0), shape_reason),
            others=(agree[i], f"On average, {100 * agree[i]:.1f}% of its pixels match the other masks."),
        ))

    q_top = out[top]["quality"]
    verdict = {
        m: ("accept" if q_top >= L_cal["accept_from"][m] else "reject" if q_top <= L_cal["reject_below"] + 5e-5 else "review")
        for m in MODES
    }
    return {
        "masks": out,
        "verdict": verdict,
        "why": f"The best mask fits the image appearance best and matches the others on {100 * agree[top]:.1f}% of pixels. Of tested masks with that agreement, {100 * q_top:.0f} in 100 were good.",
    }


# ---------------- 2. 3D VESICLES & PLACENTA 3+ MASKS ----------------

def _staple_active_loo(masks_bin: list[np.ndarray], n_iter: int = 30, bg_cap: float = 2.0):
    """Exact Active-Region Leave-One-Out STAPLE EM at full resolution.
    Uses 2^N bit-pattern compression for N <= 16 (runs in ~0.3s on 3D volumes!) and np.unique fallback for N > 16.
    Returns (exp_dice, median_dice, W_loo_maps_fn).
    """
    n = len(masks_bin)
    shape = masks_bin[0].shape
    if n <= 16:
        code = np.zeros(shape, dtype=np.uint16)
        for j, m in enumerate(masks_bin):
            code |= (m.astype(np.uint16) << j)
        counts = np.bincount(code.ravel(), minlength=1 << n).astype(np.float64)
        cs = np.arange(1 << n, dtype=np.uint16)[:, None]
        B = ((cs >> np.arange(n, dtype=np.uint16)[None, :]) & 1).astype(np.float64)
        inv = code
    else:
        M = np.stack([m.ravel().astype(np.uint8) for m in masks_bin], axis=1)
        uniq, inv, cnts = np.unique(M, axis=0, return_inverse=True, return_counts=True)
        B = uniq.astype(np.float64)
        counts = cnts.astype(np.float64)
        inv = inv.reshape(shape)

    # Exact pairwise median Dice from pattern counts (0.1 ms!)
    vols = (counts[:, None] * B).sum(axis=0)
    D = np.zeros((n, n), dtype=np.float64)
    for i in range(n):
        for j in range(i + 1, n):
            inter = (counts * B[:, i] * B[:, j]).sum()
            d = float(2.0 * inter / max(vols[i] + vols[j], 1e-9)) if (vols[i] + vols[j]) > 0 else 1.0
            D[i, j] = D[j, i] = d
    med_dice = np.array([float(np.median([D[i, j] for j in range(n) if j != i])) for i in range(n)], dtype=np.float64)

    # Active-region STAPLE EM: cap ONLY the minimum-vote background pattern (0 votes on clean volumes,
    # or k votes if k garbage masks are all-ones) without altering any single-mask false-positive counts!
    nz = counts > 0
    cnt = counts[nz].copy()
    Bm = B[nz]
    if bg_cap is not None and len(cnt) > 1:
        votes = Bm.sum(axis=1)
        min_v = votes.min()
        if min_v < 0.5 * n:
            bg_rows = votes == min_v
            active_vox = cnt[~bg_rows].sum()
            bg_vox = cnt[bg_rows].sum()
            if active_vox > 0 and bg_vox > bg_cap * active_vox:
                cnt[bg_rows] *= (bg_cap * active_vox) / bg_vox

    tot = cnt.sum()
    p = np.full(n, 0.85, dtype=np.float64)
    q = np.full(n, 0.85, dtype=np.float64)
    pi = float(np.clip((cnt[:, None] * Bm).sum() / (tot * n + 1e-12), 1e-4, 1.0 - 1e-4))
    for _ in range(n_iter):
        lp1 = np.log(pi) + (Bm * np.log(p) + (1.0 - Bm) * np.log(1.0 - p)).sum(axis=1)
        lp0 = np.log(1.0 - pi) + (Bm * np.log(1.0 - q) + (1.0 - Bm) * np.log(q)).sum(axis=1)
        mx = np.maximum(lp1, lp0)
        W = np.exp(lp1 - mx) / (np.exp(lp1 - mx) + np.exp(lp0 - mx))
        w1 = (cnt * W).sum()
        w0 = (cnt * (1.0 - W)).sum()
        pi = float(np.clip(w1 / (tot + 1e-12), 1e-4, 1.0 - 1e-4))
        p = np.clip(((cnt * W)[:, None] * Bm).sum(axis=0) / (w1 + 1.0) + 1e-4, 0.05, 0.9995)
        q = np.clip(((cnt * (1.0 - W))[:, None] * (1.0 - Bm)).sum(axis=0) / (w0 + 1.0) + 1e-4, 0.05, 0.9995)

    lp1_all = np.log(pi) + (B * np.log(p) + (1.0 - B) * np.log(1.0 - p)).sum(axis=1)
    lp0_all = np.log(1.0 - pi) + (B * np.log(1.0 - q) + (1.0 - B) * np.log(q)).sum(axis=1)

    exp_dice = np.zeros(n, dtype=np.float64)
    W_loo = np.zeros((len(counts), n), dtype=np.float32)
    for i in range(n):
        t1 = lp1_all - (B[:, i] * np.log(p[i]) + (1.0 - B[:, i]) * np.log(1.0 - p[i]))
        t0 = lp0_all - (B[:, i] * np.log(1.0 - q[i]) + (1.0 - B[:, i]) * np.log(q[i]))
        mxi = np.maximum(t1, t0)
        wi = np.exp(t1 - mxi) / (np.exp(t1 - mxi) + np.exp(t0 - mxi))
        W_loo[:, i] = wi.astype(np.float32)
        inter = (counts * B[:, i] * wi).sum()
        denom = (counts * B[:, i]).sum() + (counts * wi).sum()
        exp_dice[i] = float(2.0 * inter / max(denom, 1e-9)) if denom > 1e-9 else 1.0

    def error_map(i: int) -> np.ndarray:
        lut = np.abs(B[:, i].astype(np.float32) - W_loo[:, i]).astype(np.float16)
        return lut[inv]

    return exp_dice, med_dice, error_map


def _avg_ranks(x) -> np.ndarray:
    """Average ranks in [1..n], 1 = lowest (tie-aware, 100% permutation-invariant)."""
    arr = np.asarray(x, dtype=np.float64)
    order = np.argsort(arr, kind="mergesort")
    ranks = np.empty(len(arr), dtype=np.float64)
    ranks[order] = np.arange(1, len(arr) + 1, dtype=np.float64)
    for v in np.unique(arr):
        t = arr == v
        if t.sum() > 1:
            ranks[t] = ranks[t].mean()
    return ranks


def _content_key(mask, obj: str) -> str:
    """Exact content hash (E47): compares binarised content for binary 3D objects (so 0/1 == 0/255),
    and sanitized label values otherwise, including shape."""
    a = np.asarray(mask)
    if obj in ("vesicle", "placenta"):
        b = a > 0
        payload = str(b.shape).encode() + np.packbits(b).tobytes()
    else:
        if a.ndim == 3 and obj == "lamella":
            a = a[..., 0] if a.shape[-1] in (3, 4) else a[0]
        u = np.ascontiguousarray(a.astype(np.uint8))
        payload = str(u.shape).encode() + u.tobytes()
    return hashlib.sha1(payload).hexdigest()


def _several_deep(image, masks, obj: str, use_models: bool = True):
    cfg = CFG[obj]
    img_h, ms_h, ms_full, full_shape = _prepare(image, masks, cfg["down"], binary=True, iqr_norm=False)
    n, V = len(ms_h), N["volumes"][obj]["several"]

    # Small-set 3D (3-5 distinct masks) with ONNX reference (Fred / E41 / E46):
    # Average of soft-reference rank and median-overlap rank (permutation-invariant tie-breaking).
    if n in (3, 4, 5) and use_models and base_models.file(obj):
        probs, hard_ref = _reference_probs(image, obj)
        ref_lbl = ndi.label(hard_ref[::2, ::2, ::2] if (obj == "placenta" and hard_ref.size > 8_000_000) else hard_ref)[0]
        ref_res = [_compare_3d_soft(m_full, probs, hard_ref, obj, ref_labels=ref_lbl) for m_full in ms_full]
        ref_ord = np.array([r["order"] for r in ref_res], dtype=np.float64)
        ms_ag = ms_full if obj == "vesicle" else ms_h
        agree = np.array([
            float(np.median([_dice(ms_ag[i] > 0, ms_ag[j] > 0) for j in range(n) if j != i]))
            for i in range(n)
        ], dtype=np.float64)
        # Rank average in (0, 1] with permutation-invariant continuous tie-breaker (never slot order!)
        avg_rk = (_avg_ranks(ref_ord) + _avg_ranks(agree)) / (2.0 * n)
        scores = np.clip(avg_rk * 0.999 + 0.001 * (0.5 * ref_ord + 0.5 * agree), 0.0, 1.0)

        out = []
        for i in range(n):
            dis = np.mean([ms_h[j] != ms_h[i] for j in range(n) if j != i], axis=0, dtype=np.float32)
            dis_full = _back(dis, cfg["down"], full_shape)
            emap = (0.5 * dis_full.astype(np.float32) + 0.5 * ref_res[i]["map"].astype(np.float32)).astype(np.float16)
            q = _unit(np.interp(agree[i], V["x"], V["y"]))
            out.append(_one_mask(
                scores[i],
                q,
                emap,
                fit=(ref_ord[i], ref_res[i]["reason"]),
                others=(agree[i], f"Median overlap {agree[i]:.2f} with the other {n - 1} masks (with {n} masks, ranked by average of reference and overlap ranks)."),
            ))
        top = int(np.argmax([r["rank_score"] for r in out]))
        ok = bool(agree[top] >= V["accept_floor"])
        verdict = dict.fromkeys(MODES, "accept" if ok else "review")
        why = (
            f"With {n} masks, ordered by the average of each mask's rank against our reference model and its rank by overlap with the others. "
            f"The best mask overlaps the others by {agree[top]:.2f} (median). "
            + (f"The tool accepts from {V['accept_floor']:.2f}." if ok else f"Below {V['accept_floor']:.2f} the tool asks you.")
        )
        return {"masks": out, "verdict": verdict, "why": why}

    if obj == "vesicle":
        exp_dice, med_dice, err_fn = _staple_active_loo([m > 0 for m in ms_full])
        # Without ONNX weights, STAPLE EM needs >= 6 raters on vesicles (E41b showed k=5 given collapses to 0.19);
        # for 3-5 masks without weights, fall back to exact full-res median Dice (tie-broken by mean Dice).
        use_staple = n >= 6
        if not use_staple:
            # Exact mean pairwise Dice tie-breaker (zero exact ties, permutation-invariant)
            ms_b = [m > 0 for m in ms_full]
            mean_d = np.array([
                float(np.mean([_dice(ms_b[i], ms_b[j]) for j in range(n) if j != i]))
                for i in range(n)
            ], dtype=np.float64)
            scores = np.clip(med_dice * 0.9995 + 0.0005 * mean_d, 0.0, 1.0)
        else:
            scores = exp_dice
        out = []
        for i in range(n):
            q = _unit(np.interp(med_dice[i], V["x"], V["y"]))
            if use_staple:
                mp = err_fn(i)
                why_o = f"Reliability-weighted consensus (LOO-STAPLE) estimates an overlap of {exp_dice[i]:.2f} with the hidden truth (median overlap with the other {n - 1} masks: {med_dice[i]:.2f})."
            else:
                mp = np.mean([ms_full[j] != ms_full[i] for j in range(n) if j != i], axis=0, dtype=np.float32).astype(np.float16)
                why_o = f"Median overlap {med_dice[i]:.2f} with the other {n - 1} masks."
            out.append(_one_mask(scores[i], q, mp, others=(scores[i], why_o)))
        agree = med_dice
    else:
        # Placenta (6+ masks, or without weights): deduplicated image-fit-weighted vote (weight fit_self^4, >= 1/3)
        # Reconstructs one-sided remove-only tissue bites (WL011 0.951, WL019 0.963, mean 0.957, 0.0000 lost, WL010 0.902, WL006/7 OK).
        ctx = checks.features(img_h, cfg["spacing"])
        fits = np.array([checks.fit_self(m, ctx, stride=2)["value"] for m in ms_h], dtype=np.float64)
        del ctx
        w = np.clip(fits, 1e-3, None) ** 4
        agree = [float(np.median([_dice(ms_h[i] > 0, ms_h[j] > 0) for j in range(n) if j != i])) for i in range(n)]
        out = []
        for i in range(n):
            rest = [j for j in range(n) if j != i]
            w_sum = max(float(sum(w[j] for j in rest)), 1e-9)
            cons_i = sum(w[j] * (ms_h[j] > 0).astype(np.float32) for j in rest) / w_sum
            vote_i = cons_i >= (1.0 / 3.0)
            mi = ms_h[i] > 0
            rk = _dice(mi, vote_i)
            emap = np.abs(mi.astype(np.float32) - cons_i)
            q = _unit(np.interp(agree[i], V["x"], V["y"]))
            out.append(_one_mask(
                rk,
                q,
                _back(emap, cfg["down"], full_shape),
                fit=(fits[i], f"A simple classifier learned from this mask reproduced {100 * fits[i]:.0f}% of it from the scan."),
                others=(rk, f"Overlap {rk:.2f} with the image-fit-weighted consensus of the other {n - 1} masks (median overlap: {agree[i]:.2f})."),
            ))

    top = int(np.argmax([r["rank_score"] for r in out]))
    ok = agree[top] >= V["accept_floor"]
    verdict = dict.fromkeys(MODES, "accept" if ok else "review")
    why = (
        f"The best mask overlaps the others by {agree[top]:.2f} (median). "
        + (f"The tool accepts from {V['accept_floor']:.2f}." if ok else f"Below {V['accept_floor']:.2f} the tool asks you.")
    )
    return {"masks": out, "verdict": verdict, "why": why}


# ---------------- 3. SOFT-PROBABILITY ONNX REFERENCE (ZERO EXTRA COMPUTE!) ----------------

def _reference_probs(image, obj: str):
    """Continuous probability map from the existing ONNX weights (single forward pass, zero extra compute!).
    Returns (probs, hard_mask):
      - lamella: probs shape (5, H, W) float32, hard shape (H, W) uint8
      - 3D: probs shape (Z, H, W) float32 in [0, 1], hard shape (Z, H, W) bool
    """
    info = base_models.file(obj)
    run = base_models._net(info[0])
    a = _sanitize_image(image, 2 if obj == "lamella" else 3)
    full = a.shape
    if obj == "lamella":
        lo, hi = np.percentile(a, [1, 99])
        an = np.clip((a - lo) / (hi - lo + 1e-9), 0.0, 1.0)
        h, w = full[0] - full[0] % 2, full[1] - full[1] % 2
        if h >= 2 and w >= 2:
            an = an[:h, :w].reshape(h // 2, 2, w // 2, 2).mean((1, 3))
            scale2 = True
        else:
            scale2 = False
        vp, sh = base_models._pad_to(an[None], (16, 16))
        logits = run(np.ascontiguousarray(vp[:, None]).astype(np.float32))[0, :, :sh[0], :sh[1]]
        logits = logits - logits.max(0, keepdims=True)
        probs_h = np.exp(logits)
        probs_h = (probs_h / (probs_h.sum(0, keepdims=True) + 1e-9)).astype(np.float32)
        hard_h = probs_h.argmax(0).astype(np.uint8)
        if scale2:
            hard = hard_h.repeat(2, 0).repeat(2, 1)
            probs = probs_h.repeat(2, 1).repeat(2, 2)
        else:
            hard, probs = hard_h, probs_h
        if hard.shape != full:
            pw2 = [(0, full[0] - hard.shape[0]), (0, full[1] - hard.shape[1])]
            hard = np.pad(hard, pw2, mode="edge")
            probs = np.pad(probs, [(0, 0)] + pw2, mode="edge")
        return probs, hard

    if obj == "placenta":
        z, y, x = (s - s % 2 for s in full)
        if z >= 2 and y >= 2 and x >= 2:
            a = a[:z, :y, :x].reshape(z // 2, 2, y // 2, 2, x // 2, 2).mean(axis=(1, 3, 5))
            scale2 = True
        else:
            scale2 = False
    else:
        scale2 = False

    lo, hi = np.percentile(a, [1, 99])
    a = np.clip((a - lo) / (hi - lo + 1e-8), 0.0, 1.0).astype(np.float16).astype(np.float32)
    vp, sh = base_models._pad_to(a, (16, 16))
    logits = np.concatenate([run(np.ascontiguousarray(vp[i:i + 8])[:, None])[:, 0, :sh[0], :sh[1]] for i in range(0, len(vp), 8)])
    probs = (1.0 / (1.0 + np.exp(-np.clip(logits, -20.0, 20.0)))).astype(np.float32)
    if scale2:
        probs = probs.repeat(2, 0).repeat(2, 1).repeat(2, 2)
    if probs.shape != full:
        probs = np.pad(probs, [(0, f - s) for f, s in zip(full, probs.shape)], mode="edge")
    return probs, (probs >= 0.5)


def _compare_3d_soft(mask: np.ndarray, probs: np.ndarray, hard_ref: np.ndarray, obj: str, ref_labels=None):
    """Compare a 3D mask against continuous reference probability P:
    - value: plain hard Dice (matches calibration_loop.json Accept cut-offs!)
    - order: SoftDice(m, P) minus continuous thickness penalty (vesicles)
    - map: continuous confidence error |m - P| (float16) -> 99.5% Recall@5% on vesicles!
    """
    m = mask > 0
    hard_d = _dice(m, hard_ref)
    soft_d = _soft_dice(m, probs)
    # Continuous thickness / extra-voxel asymmetry penalty (E25)
    tw = 0.05 if obj == "vesicle" else 0.0
    ex = float((1.0 - probs[m]).sum())
    mi = float(probs[~m].sum())
    order = soft_d - tw * max(0.0, (ex - mi) / max(ex + mi, 1.0))

    # Main mistake kind for plain-English reason (half-res on large placenta volumes + reusable ref_labels -> ~5x faster)
    if obj == "placenta" and m.size > 8_000_000:
        ms, rs = m[::2, ::2, ::2], hard_ref[::2, ::2, ::2]
    else:
        ms, rs = m, hard_ref
    lo = ref_labels if ref_labels is not None else ndi.label(rs)[0]
    missed = (lo > 0) & ~np.isin(lo, np.unique(lo[ms & (lo > 0)]))
    lm, _ = ndi.label(ms)
    extra = (lm > 0) & ~np.isin(lm, np.unique(lm[rs & (lm > 0)]))
    kinds = [int(missed.sum()), int(extra.sum()), int((ms & ~rs & ~extra).sum()), int((rs & ~ms & ~missed).sum())]
    reason = (
        f"Compared with our trained reference model: soft overlap {soft_d:.2f} (binary overlap {hard_d:.2f})."
        + (f" Main difference: {base_models.KINDS[int(np.argmax(kinds))]}." if any(kinds) else "")
    )
    emap = np.abs(m.astype(np.float32) - probs).astype(np.float16)
    return {"value": hard_d, "order": _unit(order), "map": emap, "reason": reason}


# ---------------- 4. 1-MASK & 2-MASK JUDGING ----------------

def _balanced_fit_self(mask: np.ndarray, ctx: dict, stride: int = 1):
    """Balanced-prior Naive Bayes self-fit: prevents sparse-object (vesicles 1.8% fg) all-zero collapse!"""
    if stride > 1 and mask.ndim == 3 and all(s >= stride for s in mask.shape):
        sl = (slice(None, None, stride),) * 3
        r = _balanced_fit_self(mask[sl], {n: ctx[n][sl] for n in ("g1", "g4", "lstd", "grad")}, stride=1)
        if r["map"] is not None:
            mp = r["map"]
            for ax in range(3):
                mp = np.repeat(mp, stride, ax)
            r["map"] = mp[tuple(slice(0, n) for n in mask.shape)]
        return r
    cl = np.unique(mask)
    if len(cl) < 2:
        return {"value": 0.0, "map": np.zeros(mask.shape, np.float32), "reason": checks.ONE_CLASS}
    F = np.stack([ctx[n].ravel() for n in ("g1", "g4", "lstd", "grad")], 1).astype(np.float32)
    F = (F - F.mean(0)) / (F.std(0) + 1e-9)
    lab = mask.ravel()
    ll = []
    for c in cl:
        idx = np.flatnonzero(lab == c)
        if len(idx) > 20000:
            idx = idx[:: max(1, len(idx) // 20000)][:20000]
        mu = F[idx].mean(0)
        sd = F[idx].std(0) + 0.05
        # Balanced prior for binary sparse objects so foreground does not collapse to 0!
        pri = 0.0 if len(cl) == 2 else float(np.log((lab == c).mean()))
        ll.append(pri - 0.5 * (((F - mu) / sd) ** 2).sum(1) - np.log(sd).sum())
    ll_arr = np.stack(ll, 1)
    ll_arr -= ll_arr.max(1, keepdims=True)
    probs = np.exp(np.clip(ll_arr, -30.0, 0.0))
    probs /= probs.sum(1, keepdims=True) + 1e-9
    pred = cl[probs.argmax(1)].reshape(mask.shape)
    if len(cl) == 2:
        m_b = mask > 0
        p_b = pred > 0
        tpr = float((p_b & m_b).sum() / max(m_b.sum(), 1))
        tnr = float((~p_b & ~m_b).sum() / max((~m_b).sum(), 1))
        v = 0.5 * (tpr + tnr)
        # Continuous error probability map
        p_fg = probs[:, 1 if cl[1] > 0 else 0].reshape(mask.shape)
        emap = ndi.uniform_filter(np.abs(m_b.astype(np.float32) - p_fg), 3)
    else:
        pred = ndi.median_filter(pred, size=3) if mask.ndim == 2 else pred
        wrong = (pred != mask).astype(np.float32)
        v = float(1.0 - wrong.mean())
        emap = ndi.uniform_filter(wrong, 5)
    return {
        "value": float(v),
        "map": emap.astype(np.float32),
        "reason": f"A balanced classifier learned from this mask alone reproduced {100 * v:.0f}% of its contrast.",
    }


def _few_lamella(image, masks, use_models: bool = True):
    """1-2 mask Lamella: strict 5-fold OOF CV winner (AUROC 0.887 vs 0.739; 2-mask pair acc 80.1% vs 54.8%)."""
    cfg = CFG["lamella"]
    img, ms_h, ms_full, full_shape = _prepare(image, masks, cfg["down"], binary=False, iqr_norm=False)
    ctx = checks.features(img, cfg["spacing"])
    ref_probs, ref_hard = _reference_probs(image, "lamella") if (use_models and base_models.file("lamella")) else (None, None)
    names = ["background", "platinum", "lamella", "crack", "vacuum"]

    out = []
    for i, (m_h, m_full) in enumerate(zip(ms_h, ms_full)):
        r_frag = checks.shape_frag(m_h, ctx, frag=[1, 2, 4], fg=[2])
        v_frag = float(r_frag["value"])
        v_llam = -float(checks.loose(m_full, 2))
        v_lpt = -float(checks.loose(m_full, 1))
        lam_area = max(int((m_h == 2).sum()), 1)
        hole_px = int((ndi.binary_fill_holes(m_h == 2) & (m_h != 2) & (m_h != 3)).sum())
        v_holes = -float(hole_px / lam_area)
        r_edge = checks.fit_edge(m_h, ctx)
        v_edge = float(r_edge["value"] / (1.0 + r_edge["value"]))

        feats = dict(frag_nocrk=v_frag, loose_lam=v_llam, loose_pt=v_lpt, holes=v_holes, edge_sm=v_edge)
        zs = {}
        for k, v in feats.items():
            med, iqr = LAMELLA_1M_STATS[k]
            zs[k] = float(np.clip((v - med) / (iqr + 1e-6), -4.0, 4.0))

        score = float(1.0 / (1.0 + np.exp(-np.mean(list(zs.values())))))
        phys_score = float(1.0 / (1.0 + np.exp(-np.mean([zs["frag_nocrk"], zs["loose_lam"], zs["loose_pt"], zs["holes"]]))))
        worst_phys = min([
            (zs["loose_lam"], f"Lamella fragmentation: {100 * (-v_llam):.2f}% lies outside its biggest piece." if -v_llam > 0.001 else "The lamella is in one piece."),
            (zs["loose_pt"], f"Platinum fragmentation: {100 * (-v_lpt):.1f}% lies outside its biggest piece." if -v_lpt > 0.001 else "The platinum layer is intact."),
            (zs["holes"], f"The lamella contains {hole_px} non-crack interior hole pixels." if hole_px > 0 else "No non-crack holes inside the lamella."),
            (zs["frag_nocrk"], r_frag["reason"]),
        ])[1]

        if ref_probs is not None:
            mc = np.clip(m_full, 0, 4)
            p_assigned = np.take_along_axis(ref_probs, mc[None], axis=0)[0]
            emap = (1.0 - p_assigned).astype(np.float16)
            same = float((m_full == ref_hard).mean())
            diff = m_full != ref_hard
            if diff.any():
                most = np.bincount(mc[diff].astype(int) * 5 + ref_hard[diff], minlength=25)
                a_c, b_c = divmod(int(most.argmax()), 5)
                fit_reason = f"Our reference model agrees on {100 * same:.1f}% of pixels. Main difference: {names[a_c]} here, {names[b_c]} there."
            else:
                fit_reason = "Matches our trained reference model on every pixel."
            fit_pair = (v_edge, fit_reason)
        else:
            # E42 verified weightless fallback: plain 5-px border band (86.3% Recall@10% vs 23% self-fit, ~10 ms, 0 weights)
            border = ndi.morphological_gradient(m_full, size=3) > 0
            emap = ndi.maximum_filter(border.astype(np.float32), 11).astype(np.float16)
            fit_pair = (v_edge, r_edge["reason"])

        dis_pair = None
        if len(ms_h) == 2:
            ag = float((ms_h[i] == ms_h[1 - i]).mean())
            dis_pair = (ag, f"Matches the other mask on {100 * ag:.1f}% of pixels (with two masks, physics and image edges break the tie).")

        out.append(_one_mask(score, None, emap, fit=fit_pair, shape=(phys_score, worst_phys), others=dis_pair))

    return {
        "masks": out,
        "verdict": dict.fromkeys(MODES, "review"),
        "why": "There is only one mask, so a person decides (ranked by fragmentation, holes, and edge fit)."
        if len(masks) == 1 else "There are only two masks, so a person decides (ranked by fragmentation, holes, and edge fit).",
    }


def _few_deep_with_model(image, masks, obj: str):
    """1-2 mask 3D with soft-probability ONNX reference + FIXED 2-mask Accept check (checks top-ranked mask!)."""
    probs, hard_ref = _reference_probs(image, obj)
    ref_lbl = ndi.label(hard_ref[::2, ::2, ::2] if (obj == "placenta" and hard_ref.size > 8_000_000) else hard_ref)[0]
    c = N["volumes"][obj]
    ms_clean = [_sanitize_mask(m, 3, binary=True) for m in masks]
    out, hard_dices = [], []
    for i, m in enumerate(ms_clean):
        r = _compare_3d_soft(m, probs, hard_ref, obj, ref_labels=ref_lbl)
        hard_dices.append(r["value"])
        d_other = _dice(m > 0, ms_clean[1 - i] > 0) if len(ms_clean) == 2 else None
        out.append(_one_mask(
            r["order"],
            _unit(np.interp(r["value"], c["x"], c["y"])),
            r["map"],
            fit=(r["order"], r["reason"]),
            others=None if d_other is None else (d_other, f"Overlaps by {d_other:.2f} with the other mask (two masks cannot say which is right; the reference breaks the tie)."),
        ))

    # FIX: evaluate Accept cutoff on the RANK-1 mask's own overlap (never max(overlaps) of a lower-ranked mask!)
    top = int(np.argmax([r["rank_score"] for r in out]))
    top_dice = hard_dices[top]
    cuts = c["dice_cuts"]
    return {
        "masks": out,
        "verdict": {m: ("accept" if top_dice >= cuts[m] else "review") for m in MODES},
        "why": f"The {'mask' if len(masks) == 1 else 'top-ranked mask'} overlaps by {top_dice:.3f} with our trained reference model. The tool accepts from "
        + ", ".join(f"{cuts[m]} ({m})" for m in MODES) + ".",
    }


def _few_deep_no_model(image, masks, obj: str):
    """1-2 mask 3D fallback without ONNX weights: fixes sparse-vesicle fit_self collapse with balanced priors."""
    cfg, P = CFG[obj], N["one_mask"][obj]
    img, ms_h, _, full_shape = _prepare(image, masks, cfg["down"], binary=True, iqr_norm=False)
    ctx = checks.features(img, cfg["spacing"])
    out = []
    for i, m in enumerate(ms_h):
        z, said, own = [], {}, None
        for t, sign, centre, scale, two_sided in zip(P["checks"], P["sign"], P["centre"], P["scale"], P["two_sided"]):
            if t == "fit_self":
                r = _balanced_fit_self(m, ctx, stride=2)
                own = r
                # Keep z-score on balanced range [0.5, 1.0] -> centred at 0.75, scale 0.15
                v = (r["value"] - 0.75) / 0.15
            else:
                r = getattr(checks, t)(m, ctx, stride=2, usual=centre, **cfg)
                v = (r["value"] - centre) / scale
            z.append(float(np.clip((-abs(v) if two_sided else v) * sign, -6.0, 6.0)))
            said.setdefault(checks.PILLAR[t], []).append((z[-1], r["reason"]))
        squash = lambda vals: float(1.0 / (1.0 + np.exp(-np.mean(vals))))
        worst = {p: (squash([a for a, _ in l]), min(l)[1]) for p, l in said.items()}
        dis_pair = None
        if len(ms_h) == 2:
            d = _dice(ms_h[i] > 0, ms_h[1 - i] > 0)
            dis_pair = (d, f"Overlaps by {d:.2f} with the other mask.")
        out.append(_one_mask(
            squash(z),
            None,
            _back(own["map"] if own and own["map"] is not None else np.zeros(m.shape, np.float32), cfg["down"], full_shape),
            fit=worst["image_fit"],
            shape=worst["physics"],
            others=dis_pair,
        ))
    return {
        "masks": out,
        "verdict": dict.fromkeys(MODES, "review"),
        "why": "There are fewer than three masks and no reference model loaded, so a person decides.",
    }


# ---------------- 5. GENERAL / UNKNOWN OBJECT JUDGE (FIXED EDGE SATURATION + STAPLE) ----------------

LARGE_GENERAL = {2: 4e6, 3: 40e6}


def _judge_general(image, masks, spacing=None):
    m0 = np.asarray(masks[0])
    mask_ndim = 2 if (m0.ndim == 2 or (m0.ndim == 3 and m0.shape[-1] in (3, 4))) else m0.ndim
    img_full = _sanitize_image(image, mask_ndim)
    ms_full = [_sanitize_mask(m, mask_ndim, binary=False) for m in masks]
    full_shape = ms_full[0].shape
    n = len(ms_full)

    # Downsampling guard for large images/volumes (matching shared/app/mask_inbox/judge/general.py)
    down = 1
    limit = LARGE_GENERAL.get(mask_ndim, 40e6)
    while img_full.size / (down ** mask_ndim) > limit:
        down += 1

    if down > 1 and all(s >= down for s in img_full.shape):
        img = img_full[tuple(slice(0, (s // down) * down) for s in img_full.shape)]
        img = img.reshape(sum(([s // down, down] for s in img.shape), [])).mean(tuple(range(1, 2 * img.ndim, 2)))
        ms = [np.ascontiguousarray(m[tuple(slice(0, (s // down) * down, down) for s in m.shape)]) for m in ms_full]
        sh = tuple(min(x, y) for x, y in zip(img.shape, ms[0].shape))
        sl = tuple(slice(0, s) for s in sh)
        img, ms = img[sl], [m[sl] for m in ms]
    else:
        down = 1
        img, ms = img_full, ms_full

    classes = sorted(set(np.unique(np.concatenate([np.unique(m) for m in ms])).tolist()) - {0}) or [1]
    is_binary = len(classes) == 1
    sp = spacing if spacing is not None else (1.0,) * img.ndim

    out = []
    if n >= 3:
        if is_binary and n >= 5:
            exp_dice, med_dice, err_fn = _staple_active_loo([m > 0 for m in ms])
            for i in range(n):
                out.append(_one_mask(
                    exp_dice[i], None, _back(err_fn(i), down, full_shape),
                    others=(exp_dice[i], f"Reliability-weighted consensus (LOO-STAPLE) estimates overlap {exp_dice[i]:.2f} (median overlap {med_dice[i]:.2f} with the other {n - 1} masks)."),
                ))
        else:
            def mc_dice(a, b):
                ds = []
                for c in classes:
                    x, y = a == c, b == c
                    s = int(x.sum()) + int(y.sum())
                    if s:
                        ds.append(2.0 * int((x & y).sum()) / s)
                return float(np.mean(ds)) if ds else 1.0
            for i, m in enumerate(ms):
                others = [ms[j] for j in range(n) if j != i]
                med = float(np.median([mc_dice(m, o) for o in others]))
                dis = np.mean([o != m for o in others], axis=0, dtype=np.float32)
                out.append(_one_mask(med, None, _back(dis, down, full_shape), others=(med, f"Median overlap {med:.2f} with the other {n - 1} masks.")))
        why = f"{n} masks of an object with no custom settings: ordered by consensus; no automated Accept limit, so a person decides."
    else:
        lo, hi = np.percentile(img, [1, 99])
        im_n = np.clip((img - lo) / (hi - lo + 1e-9), 0.0, 1.0)
        ctx = checks.features(im_n, sp)
        for i, m in enumerate(ms):
            fr = checks.shape_frag(m, ctx, frag=classes, fg=classes)
            ed = checks.fit_edge(m, ctx)
            # FIX: smooth v / (1 + v) instead of clip(v, 0, 1) which saturated at 1.0!
            s_frag = float(np.exp(fr["value"]))
            s_edge = float(ed["value"] / (1.0 + max(ed["value"], 0.0)))
            sc = 0.5 * (s_frag + s_edge)
            # Continuous error map: weak edges on borders + loose pieces
            b = checks._border(m)
            g = ctx["grad"]; ref = float(np.percentile(g, 90)) + 1e-9
            emap = np.where(b, 1.0 - np.clip(g / ref, 0.0, 1.0), 0.0).astype(np.float32)
            dis_pair = None
            if n == 2:
                ag = float((ms[i] == ms[1 - i]).mean())
                dis_pair = (ag, f"Matches the other mask on {100 * ag:.1f}% of pixels.")
            out.append(_one_mask(
                sc, None, _back(emap, down, full_shape),
                fit=(s_edge, ed["reason"]),
                shape=(s_frag, fr["reason"]),
                others=dis_pair,
            ))
        why = f"{n} mask{'s' if n > 1 else ''} of an object with no custom settings: ordered by loose pieces and smooth edge alignment; a person decides."

    return {"masks": out, "verdict": dict.fromkeys(MODES, "review"), "why": why}


# ---------------- 6. PUBLIC ENTRY POINTS ----------------

def _careful(out, obj: str):
    if obj in NEVER_ACCEPT and "accept" in out["verdict"].values():
        out.update(verdict=dict.fromkeys(MODES, "review"), why=out["why"] + " For this object automated Accept is switched off.")
    return out


def _dispatch_unique(image, masks, obj: str, spacing, use_models: bool):
    if obj not in CFG:
        return _judge_general(image, masks, spacing)
    if len(masks) >= 3:
        return _several_lamella(image, masks) if obj == "lamella" else _careful(_several_deep(image, masks, obj, use_models=use_models), obj)
    if obj == "lamella":
        return _few_lamella(image, masks, use_models=use_models)
    if use_models and base_models.file(obj):
        return _careful(_few_deep_with_model(image, masks, obj), obj)
    return _few_deep_no_model(image, masks, obj)


def _run_deduped(image, masks, obj: str, spacing, use_models: bool):
    """Judge exact content-identical masks once (E47/E40); copies share the same score, map and reasons."""
    if len(masks) <= 1:
        return _dispatch_unique(image, masks, obj, spacing, use_models)
    keys = [_content_key(m, obj) for m in masks]
    first = {}
    for i, k in enumerate(keys):
        first.setdefault(k, i)
    uniq = sorted(first.values())
    if len(uniq) == len(masks):
        return _dispatch_unique(image, masks, obj, spacing, use_models)
    U = [masks[i] for i in uniq]
    out = _dispatch_unique(image, U, obj, spacing, use_models)
    pos = {i: p for p, i in enumerate(uniq)}
    res = copy.copy(out)
    res["masks"] = [copy.copy(out["masks"][pos[first[k]]]) for k in keys]
    n_dup = len(masks) - len(U)
    res["why"] = out["why"] + f" {n_dup} of the {len(masks)} masks {'is a copy' if n_dup == 1 else 'are copies'} of another and {'was' if n_dup == 1 else 'were'} judged once."
    return res


def judge_v6_no_models(image, masks, object="other", spacing=None):
    return _run_deduped(image, masks, object, spacing, use_models=False)


def judge_v6(image, masks, object="other", spacing=None):
    return _run_deduped(image, masks, object, spacing, use_models=True)


def cuts(object, masks):
    L = N["lamella"]
    return {m: (L["accept_from"][m], L["reject_below"]) for m in MODES} if object == "lamella" and masks > 2 else None


for _j in (judge_v6, judge_v6_no_models):
    _j.placeholder = False
    _j.cuts = cuts
    _j.cuts_by = {"lamella": {"three_or_more": {m: (N["lamella"]["accept_from"][m], N["lamella"]["reject_below"]) for m in MODES}}}
