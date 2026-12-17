"""Fast local pilot of Fred's 8 blind human visual clues on top of Judge v6.

STRICTLY runs ONLY on Fred's `look` half (65 images, 21 sequences from workspaces/fred/failures/split.csv).
NEVER reads `check` (67) or `holdout` (37).

Run:
    python workspaces/fred/visual-puzzles/pilot_clues.py
"""
from __future__ import annotations

import csv
import io
import json
import pathlib
import sys
import time
import zipfile
from collections import defaultdict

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
    raise FileNotFoundError("data/fibsem not found")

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


def _pure_core_and_agree(ms: list[np.ndarray], erode_r: int):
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
    # Fast exact dilation using separable 1D maximum filter (10-20x faster than binary_dilation)
    near = ndi.maximum_filter(bd | (~ag_2d), size=2 * erode_r + 1)
    core = (ag_2d & (~near)).ravel()
    return L, agree, disp, core, n_masks


def _fit_gaussian_lp(F: np.ndarray, L: np.ndarray, agree: np.ndarray, disp: np.ndarray, core: np.ndarray, n_masks: int):
    F_disp = F[disp]
    d = F.shape[1]
    min_supermaj = max(2, int(np.ceil(0.75 * n_masks)))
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
        C = np.atleast_2d(np.cov(Z.T)) + 1e-3 * np.eye(d)
        Ci = np.linalg.inv(C)
        dd = F_disp - mu
        ll[:, k] = -0.5 * (np.einsum("ij,jk,ik->i", dd, Ci, dd) + np.linalg.slogdet(C)[1])
    lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
    return lp


def _grabcut_border_cost(img_iqr: np.ndarray, ms: list[np.ndarray], lam: float = 2.0, class_weights=None, skip_cracks: bool = False):
    """Contrast-sensitive Potts / GrabCut border penalty:
    hugging a strong image edge costs ~0; crossing flat intensity costs ~lam.
    """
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
            cost = float(wv[mv].sum() + wh[mh].sum())
        else:
            # Weight each boundary edge by max(w[c1], w[c2])
            cw = np.asarray(class_weights, dtype=np.float64)
            fv = np.maximum(cw[m[1:, :]], cw[m[:-1, :]])
            fh = np.maximum(cw[m[:, 1:]], cw[m[:, :-1]])
            cost = float((wv * fv)[mv].sum() + (wh * fh)[mh].sum())
        out.append(lam * cost)
    return np.array(out, dtype=np.float64)


def _local_appearance_lp(img_iqr: np.ndarray, L: np.ndarray, agree: np.ndarray, disp: np.ndarray, core: np.ndarray, n_masks: int, sigma_loc: float = 40.0):
    """Spatially-local pure-core Gaussian appearance per pixel (Mystery 5: compare against ADJACENT region!)."""
    H, W = img_iqr.shape
    disp_2d = disp.reshape(H, W)
    core_2d = core.reshape(H, W)
    ag_2d = agree.reshape(H, W)
    l0 = L[:, 0].reshape(H, W)
    min_supermaj = max(2, int(np.ceil(0.75 * n_masks)))

    # Use lightly smoothed brightness (sigma=1.5) + raw img for sharp local contrast
    f1 = ndi.gaussian_filter(img_iqr, 1.5).astype(np.float64)
    f1_sq = f1 * f1
    n_disp = int(disp.sum())
    ll = np.full((n_disp, 5), -1e9, dtype=np.float64)

    for k in range(5):
        mask_k = core_2d & (l0 == k)
        if mask_k.sum() < 20:
            mask_k = ag_2d & (l0 == k)
        if mask_k.sum() < 20:
            mask_k = ((L == k).sum(1) >= min_supermaj).reshape(H, W)
        if mask_k.sum() < 20:
            continue
        w = mask_k.astype(np.float64)
        # Global fallback stats
        g_mu = float(f1[mask_k].mean())
        g_var = float(f1[mask_k].var()) + 1e-3

        # Compute large-radius Gaussian smooth on 4x downsampled grid (16x faster, identical at sigma>=24)
        s = 4
        w_s = w[::s, ::s]
        f1_s = f1[::s, ::s]
        sig_s = sigma_loc / s
        w_loc_s = ndi.gaussian_filter(w_s, sig_s, mode="nearest")
        s1_loc_s = ndi.gaussian_filter(w_s * f1_s, sig_s, mode="nearest")
        s2_loc_s = ndi.gaussian_filter(w_s * f1_s * f1_s, sig_s, mode="nearest")
        w_loc = np.repeat(np.repeat(w_loc_s, s, axis=0), s, axis=1)[:H, :W]
        s1_loc = np.repeat(np.repeat(s1_loc_s, s, axis=0), s, axis=1)[:H, :W]
        s2_loc = np.repeat(np.repeat(s2_loc_s, s, axis=0), s, axis=1)[:H, :W]

        # Shrink toward global where local support is tiny
        prior_w = 0.02
        mu_loc = (s1_loc + prior_w * g_mu) / (w_loc + prior_w)
        ex2_loc = (s2_loc + prior_w * (g_var + g_mu * g_mu)) / (w_loc + prior_w)
        var_loc = np.maximum(ex2_loc - mu_loc * mu_loc, 0.015)

        x = f1[disp_2d]
        mu_d = mu_loc[disp_2d]
        v_d = var_loc[disp_2d]
        ll[:, k] = -0.5 * ((x - mu_d) ** 2 / v_d + np.log(v_d))

    lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
    return lp


def _vacuum_gradient_penalty(img_iqr: np.ndarray, ms: list[np.ndarray], disp_2d: np.ndarray, weight: float = 1.0):
    """Mystery 9: Vacuum should be one uniform intensity, not sitting on an intensity ramp."""
    gy, gx = np.gradient(ndi.gaussian_filter(img_iqr, 1.5))
    gmag = np.hypot(gy, gx)
    # Normalize gradient by median gradient across image
    g_norm = gmag / (float(np.percentile(gmag, 90)) + 1e-6)
    g_d = g_norm[disp_2d]
    return np.array([weight * float(g_d[m[disp_2d] == 4].sum()) for m in ms], dtype=np.float64)


def _pt_lamella_jagged_penalty(ms: list[np.ndarray], weight: float = 2.0):
    """Mystery 4: Pt-Lamella boundary should be smooth/straight (penalize jagged Pt<->Lamella perimeter)."""
    out = []
    for m in ms:
        pv = ((m[1:, :] == 1) & (m[:-1, :] == 2)) | ((m[1:, :] == 2) & (m[:-1, :] == 1))
        ph = ((m[:, 1:] == 1) & (m[:, :-1] == 2)) | ((m[:, 1:] == 2) & (m[:, :-1] == 1))
        out.append(weight * float(pv.sum() + ph.sum()))
    return np.array(out, dtype=np.float64)


def score_image(raw: np.ndarray, ms_raw: list[np.ndarray], behind: list[bool]) -> dict[str, int]:
    """Return predicted argmax index for every candidate rule on one image."""
    # Half-res prep (exact Judge v6)
    img2, ms2, _, _ = j6._prepare(raw, ms_raw, down=2, binary=False, iqr_norm=True)
    L2, ag2, disp2, core2, n = _pure_core_and_agree(ms2, erode_r=3)
    disp2_2d = disp2.reshape(img2.shape)
    idx2 = np.arange(int(disp2.sum()))

    def pick(scores: np.ndarray) -> int:
        eff = scores.copy()
        span = max(float(eff.max() - eff.min()), 1.0)
        for i, b in enumerate(behind):
            if b:
                eff[i] -= 10.0 * span + 1e6
        return int(np.argmax(eff))

    if not disp2.any():
        return {k: 0 for k in ["base_v6"]}

    # Features at half-res
    m3 = ndi.gaussian_filter(img2, 3.0)
    m8 = ndi.gaussian_filter(img2, 8.0)
    sd3 = np.sqrt(np.maximum(ndi.gaussian_filter(img2 * img2, 3.0) - m3 * m3, 0.0))
    m1 = ndi.gaussian_filter(img2, 1.0)
    sd1 = np.sqrt(np.maximum(ndi.gaussian_filter(img2 * img2, 1.0) - m1 * m1, 0.0))

    F_base = np.stack([m3, m8, np.log(sd3 + 1e-3)], -1).reshape(-1, 3).astype(np.float64)
    F_base = (F_base - F_base.mean(0)) / (F_base.std(0) + 1e-6)

    F_fine = np.stack([m1, m3, m8, np.log(sd1 + 1e-3), np.log(sd3 + 1e-3)], -1).reshape(-1, 5).astype(np.float64)
    F_fine = (F_fine - F_fine.mean(0)) / (F_fine.std(0) + 1e-6)

    lp_base = _fit_gaussian_lp(F_base, L2, ag2, disp2, core2, n)
    lp_fine = _fit_gaussian_lp(F_fine, L2, ag2, disp2, core2, n)
    lp_loc40 = _local_appearance_lp(img2, L2, ag2, disp2, core2, n, sigma_loc=40.0)
    lp_loc80 = _local_appearance_lp(img2, L2, ag2, disp2, core2, n, sigma_loc=80.0)

    bd_flat = np.array([j6._proper_border_2d(m) for m in ms2], dtype=np.float64)
    L2_disp = L2[disp2]
    data_base = np.array([float(lp_base[idx2, L2_disp[:, a]].sum()) for a in range(n)])
    data_fine = np.array([float(lp_fine[idx2, L2_disp[:, a]].sum()) for a in range(n)])
    data_loc40 = np.array([float(lp_loc40[idx2, L2_disp[:, a]].sum()) for a in range(n)])
    data_loc80 = np.array([float(lp_loc80[idx2, L2_disp[:, a]].sum()) for a in range(n)])

    # Mystery 2: class-weighted data term (Vacuum=1.5, Lamella=1.2, Cracks=1.2, Bg=1.0, Pt=0.5)
    cw_vec = np.array([1.0, 0.5, 1.2, 1.2, 1.5])
    # Weight each disputed pixel by max class weight among masks that disagree there
    pix_w = cw_vec[L2_disp].max(axis=1)
    data_cw = np.array([float((lp_base[idx2, L2_disp[:, a]] * pix_w).sum()) for a in range(n)])

    # GrabCut / Contrast-sensitive border costs
    gc_all_1 = _grabcut_border_cost(img2, ms2, lam=1.5)
    gc_all_3 = _grabcut_border_cost(img2, ms2, lam=3.0)
    gc_all_6 = _grabcut_border_cost(img2, ms2, lam=6.0)
    gc_cw = _grabcut_border_cost(img2, ms2, lam=3.0, class_weights=[1.0, 0.4, 1.3, 0.0, 2.0], skip_cracks=True)
    gc_nocrk = _grabcut_border_cost(img2, ms2, lam=3.0, skip_cracks=True)

    # Mystery 9 & Mystery 4 targeted penalties
    vac_grad = _vacuum_gradient_penalty(img2, ms2, disp2_2d, weight=2.0)
    pt_lam_jag = _pt_lamella_jagged_penalty(ms2, weight=2.0)

    # Full-res check (H1b): down=1 with sharp sigma=(1.5, 5, 14)
    img1, ms1, _, _ = j6._prepare(raw, ms_raw, down=1, binary=False, iqr_norm=True)
    L1, ag1, disp1, core1, _ = _pure_core_and_agree(ms1, erode_r=6)
    idx1 = np.arange(int(disp1.sum()))
    L1_disp = L1[disp1]
    f1_1 = ndi.gaussian_filter(img1, 1.5)
    f1_5 = ndi.gaussian_filter(img1, 5.0)
    f1_14 = ndi.gaussian_filter(img1, 14.0)
    sd1_3 = np.sqrt(np.maximum(ndi.gaussian_filter(img1 * img1, 3.0) - ndi.gaussian_filter(img1, 3.0) ** 2, 0.0))
    F1 = np.stack([f1_1, f1_5, f1_14, np.log(sd1_3 + 1e-3)], -1).reshape(-1, 4).astype(np.float64)
    F1 = (F1 - F1.mean(0)) / (F1.std(0) + 1e-6)
    lp1 = _fit_gaussian_lp(F1, L1, ag1, disp1, core1, n)
    data1 = np.array([float(lp1[idx1, L1_disp[:, a]].sum()) for a in range(n)])
    bd1_flat = np.array([j6._proper_border_2d(m) for m in ms1], dtype=np.float64)
    gc1 = _grabcut_border_cost(img1, ms1, lam=4.0, skip_cracks=True)
    gc1_cw = _grabcut_border_cost(img1, ms1, lam=4.0, class_weights=[1.0, 0.4, 1.3, 0.0, 2.0], skip_cracks=True)

    return {
        "base_v6": pick(data_base - bd_flat),
        "H1a_fine_scale": pick(data_fine - bd_flat),
        "H1b_fullres_flat": pick(data1 - bd1_flat),
        "H2_class_weight": pick(data_cw - bd_flat),
        "H2b_vac_uniform": pick(data_base - bd_flat - vac_grad),
        "H3a_local40_only": pick(data_loc40 - bd_flat),
        "H3b_base_plus_loc40": pick(data_base + 0.5 * data_loc40 - bd_flat),
        "H3c_base_plus_loc80": pick(data_base + 0.5 * data_loc80 - bd_flat),
        "H5a_grabcut_1.5": pick(data_base - gc_all_1),
        "H5b_grabcut_3.0": pick(data_base - gc_all_3),
        "H5c_grabcut_6.0": pick(data_base - gc_all_6),
        "H5d_grabcut_nocrk": pick(data_base - gc_nocrk),
        "H5e_grabcut_classw": pick(data_base - gc_cw),
        "H6_pt_lam_smooth": pick(data_base - bd_flat - pt_lam_jag),
        "COMBO_fine_gc_loc": pick(data_fine + 0.5 * data_loc40 - gc_cw),
        "COMBO_fullres_gc": pick(data1 - gc1),
        "COMBO_fullres_gc_cw": pick(data1 - gc1_cw),
    }


def main():
    t0 = time.time()
    half_map = {r["sequence"]: r["half"] for r in csv.DictReader(open(REPO / "workspaces/fred/failures/split.csv"))}
    split_file = json.loads((REPO / "shared/splits/lamella_split.json").read_text(encoding="utf-8"))
    seq_of = {iid: c["cluster_id"] for c in split_file["clusters"] for iid in c["ids"]}
    bits_of = {iid: c["bits"] for c in split_file["clusters"] for iid in c["ids"]}
    look_ids = sorted(iid for iid in split_file["dev"] if half_map.get(seq_of[iid]) == "look")
    assert len(look_ids) == 65

    data_rows = {r["image_id"]: r for r in csv.DictReader(open(DATA_ROOT / "data.csv"))}
    key_rows = {r["image_id"]: r for r in csv.DictReader(open(DATA_ROOT / "key.csv"))}

    fred_8_wins = {"img_0022", "img_0061", "img_0066", "img_0010", "img_0097", "img_0043", "img_0018", "img_0140"}

    hits = defaultdict(dict)
    for idx, iid in enumerate(look_ids, 1):
        row, krow = data_rows[iid], key_rows[iid]
        raw = _read_tif(row["image"])
        if raw.ndim == 3:
            raw = raw[..., 0]
        slots = ["A", "B", "C", "D"]
        roles = [krow[s] for s in slots]
        p_idx = roles.index("proofread")
        ms_raw = [_read_tif(row[f"label_{s}"]) for s in slots]
        shares = [j6.checks.loose(m, 2) for m in ms_raw]
        split = [s > j6.ONE_PIECE for s in shares]
        behind = [s and not all(split) for s in split]

        preds = score_image(raw, ms_raw, behind)
        for name, pred in preds.items():
            hits[name][iid] = int(pred == p_idx)
        if idx % 15 == 0 or idx == len(look_ids):
            print(f"  processed {idx}/{len(look_ids)} look images ({time.time() - t0:.1f}s)...", flush=True)

    seqs = sorted({seq_of[i] for i in look_ids})
    seqs8 = sorted({seq_of[i] for i in look_ids if bits_of[i] == 8})
    seqs16 = sorted({seq_of[i] for i in look_ids if bits_of[i] == 16})

    def seq_mean(hdict, slist):
        return float(np.mean([np.mean([hdict[i] for i in look_ids if seq_of[i] == s]) for s in slist]))

    base = hits["base_v6"]
    print(f"\n=== PILOT ON FRED'S LOOK HALF (n={len(look_ids)}, {len(seqs)} seqs; 0 check, 0 holdout) ===")
    print(f"{'Method':22s} | {'All Img':>7s} | {'All Seq':>7s} | {'8b Seq':>7s} | {'16b Seq':>7s} | {'Fred8':>5s} | {'Fix/Brk':>7s}")
    print("-" * 82)
    rows = []
    for name, hd in hits.items():
        ai = np.mean([hd[i] for i in look_ids])
        asq = seq_mean(hd, seqs)
        s8 = seq_mean(hd, seqs8)
        s16 = seq_mean(hd, seqs16)
        f8 = sum(hd[i] for i in fred_8_wins)
        fix = sum(1 for i in look_ids if hd[i] and not base[i])
        brk = sum(1 for i in look_ids if not hd[i] and base[i])
        rows.append((asq, ai, name, s8, s16, f8, fix, brk))
    for asq, ai, name, s8, s16, f8, fix, brk in sorted(rows, reverse=True):
        print(f"{name:22s} | {100*ai:6.1f}% | {100*asq:6.1f}% | {100*s8:6.1f}% | {100*s16:6.1f}% | {f8:2d}/8  | +{fix:2d}/-{brk:2d}")


if __name__ == "__main__":
    main()
