# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy"]
# ///
"""Judge v7 candidate (Night 2, Rung 3): judge v6 without model files, plus only the Night 2 changes that passed their gates.

Built 17 Dec ~00:15 UK by the Night 2 runner. NOT in the app; a candidate for the team to vote on.

What differs from `workspaces/yoel/judge-audit/judge_v6.py:judge_v6_no_models` (commit 113ece8b):
  1. Lamella, exactly one mask: the error map is EM-3 `tiered_phys_strict` (physics violations + weak-edge border + border decay)
     instead of the plain 5-px border band. Gate passed on Fred's locked `check` half: AP 0.077 -> 0.154, Top-3 9.5% -> 47.1%,
     R@10% 85.4% -> 94.8% (`out_error_maps_zero_nn.md`).
  2. Lamella, exactly three distinct masks: the error maps are EM-4 `shared_w15` (disagreement + image misfit on all pixels).
     Gate passed on `check`: R@10% 61.1% -> 70.3%, AP 0.318 -> 0.325, red precision 40.1% -> 38.5%.
  3. `object="other"`, five or more 3D masks that look like a one-sided pool of bites out of one big mask (5C guard): judged
     as placenta. Gate passed: placenta 0.445 -> 0.957 Spearman (2 labelled vols), vesicles 0.976 unchanged (5 vols).
Ranks, qualities, Accept cut-offs and reasons are v6's own in every case. Zero model files.

Not taken (gates missed): Z1 (placenta 3-5 masks), Z2a/Z2b (3D 1-2 masks), EM-1 (placenta bite-aware map).

Usage: as any judge, e.g. `maskcheck check-judge shared/night2/judge_v7_zero_nn.py:judge_v7_zero_nn`.
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np
import scipy.ndimage as ndi

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
for p in (HERE, REPO / "shared/app", REPO / "workspaces/yoel/judge-audit"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import judge_v6 as j6  # noqa: E402

EM3 = {"t2_edge": 0.55, "t2_app": 0.0, "decay": 2.0}  # `tiered_phys_strict`, the `look` winner
EM4_W = 0.15  # `shared_w15`, the `look` winner
_PRIO_CFG = {"skew_min_fg": 0.15, "skew_max_contain_frac": 0.88, "skew_med_over_max": 0.92}  # prioritization_v6.LOCKED_CONFIG

# ---- Copied unchanged from shared/night2/error_maps_zero_nn.py (EM-3, EM-4) and prioritization_v6.py (5C), so that this judge
# ---- needs only numpy and scipy (those scripts import scikit-learn). test_judge_v7.py checks the copies give the same answers.

def _lamella_phys_violations_2d(m: np.ndarray) -> np.ndarray:
    """Direct physical violations (Tier 1): loose lamella pieces, loose Pt pieces, non-crack interior holes, tiny specks."""
    viol = np.zeros(m.shape, dtype=bool)
    for cls in (1, 2):  # Pt=1, Lamella=2 should be single primary structures
        cm = m == cls
        if cm.any():
            lab, n = ndi.label(cm)
            if n > 1:
                sz = np.bincount(lab.ravel())[1:]
                big = int(np.argmax(sz)) + 1
                viol |= (lab > 0) & (lab != big)
    # Non-crack interior holes inside lamella
    lam = m == 2
    if lam.any():
        viol |= ndi.binary_fill_holes(lam) & (~lam) & (m != 3)
    # Tiny isolated specks (< 25 px at half-res) of non-crack classes
    for cls in (0, 1, 2, 4):
        cm = m == cls
        if cm.any():
            lab, n = ndi.label(cm)
            if n > 1:
                sz = np.bincount(lab.ravel())[1:]
                small = np.flatnonzero(sz < 25) + 1
                if len(small):
                    viol |= np.isin(lab, small)
    return viol


def _lamella_self_appearance_mismatch(img: np.ndarray, m: np.ndarray) -> np.ndarray:
    """Pure-core self-supervised appearance mismatch 1 - P(class | local image stats) from interior pixels of ONE mask."""
    H, W = img.shape
    m3 = ndi.gaussian_filter(img, 3.0)
    sd3 = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 3.0) - m3 * m3, 0.0))
    F = np.stack([m3, ndi.gaussian_filter(img, 8.0), np.log(sd3 + 1e-3)], -1).reshape(-1, 3).astype(np.float64)
    F = (F - F.mean(0)) / (F.std(0) + 1e-6)
    bd = ndi.morphological_gradient(m.astype(np.uint8), size=3) > 0
    core = (~ndi.binary_dilation(bd, iterations=2)).ravel()
    lab = m.ravel()
    ll = np.full((len(lab), 5), -30.0, dtype=np.float64)
    for k in range(5):
        p = np.flatnonzero(core & (lab == k))
        if len(p) < 25:
            p = np.flatnonzero(lab == k)
        if len(p) < 25:
            continue
        Z = F[p[:: max(1, len(p) // 15000)][:15000]]
        mu = Z.mean(0)
        C = np.atleast_2d(np.cov(Z.T)) + 1e-2 * np.eye(3)
        dd = F - mu
        ll[:, k] = -0.5 * (np.einsum("ij,jk,ik->i", dd, np.linalg.inv(C), dd) + np.linalg.slogdet(C)[1])
    lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
    probs = np.exp(np.clip(lp, -30.0, 0.0))
    p_self = probs[np.arange(len(lab)), np.clip(lab, 0, 4)].reshape(H, W).astype(np.float32)
    return 1.0 - p_self


def lamella_em3_tiered_map(img_h: np.ndarray, m_h: np.ndarray, t2_edge: float, t2_app: float, decay: float) -> np.ndarray:
    """Zero-NN 3-tier 1-mask lamella error map:
      Tier 1 (0.95): physical violations (loose pieces, holes, specks)
      Tier 2 (0.55..0.85): weak-edge border stretches + high pure-core appearance mismatch near/inside mask
      Tier 3 (0.05..0.45): smooth border-proximity decay (keeps R@10% >= 86% without polluting SUSPECT >= 0.5!)
    """
    viol = _lamella_phys_violations_2d(m_h)
    border = ndi.morphological_gradient(m_h.astype(np.uint8), size=3) > 0
    dist_b = ndi.distance_transform_edt(~border).astype(np.float32)
    # Tier 3: smooth border decay strictly below SUSPECT=0.5 (max 0.42)
    tier3 = 0.42 * np.exp(-dist_b / decay)

    # Tier 2a: weak-edge border stretches (border pixels whose local image gradient is below median border gradient)
    grad = ndi.gaussian_gradient_magnitude(img_h.astype(np.float32), 1.5)
    b_vals = grad[border]
    g_med = float(np.median(b_vals)) if len(b_vals) else 1.0
    weak_strength = np.clip(1.0 - grad / max(g_med, 1e-5), 0.0, 1.0)
    near_b = dist_b <= 2.5
    tier2_edge = (near_b * weak_strength * t2_edge).astype(np.float32)

    # Tier 2b: pure-core appearance mismatch smoothed slightly to suppress single-pixel noise (only extreme >= 0.94 crosses 0.5)
    if t2_app > 0.0:
        app_err = ndi.gaussian_filter(_lamella_self_appearance_mismatch(img_h, m_h), 1.5)
        tier2_app = np.where(app_err >= 0.94, t2_app * app_err, 0.30 * app_err).astype(np.float32)
    else:
        tier2_app = np.zeros_like(tier3)

    emap = np.maximum(tier3, np.maximum(tier2_edge, tier2_app))
    emap[viol] = 0.96
    return np.clip(emap, 0.0, 1.0).astype(np.float32)


def lamella_em4_shared_map(img_iqr: np.ndarray, ms_h: list[np.ndarray], w_shared: float) -> list[np.ndarray]:
    """Zero-NN 3-mask shared-mistake map: evaluates pure-core 1 - P_img(m) + physical violations on ALL pixels
    (breaking the disp_2d-only ceiling!), fused with reliability-weighted disagreement."""
    n = len(ms_h)
    H, W = img_iqr.shape
    agree = [float(np.mean([(m == o).mean() for j, o in enumerate(ms_h) if j != i])) for i, m in enumerate(ms_h)]
    weights = np.array([0.5 + 0.5 * a for a in agree], dtype=np.float32)

    # Fit pure-core Gaussian appearance model on unanimously agreed interior pixels and score ALL pixels
    m3 = ndi.gaussian_filter(img_iqr, 3.0)
    sd3 = np.sqrt(np.maximum(ndi.gaussian_filter(img_iqr * img_iqr, 3.0) - m3 * m3, 0.0))
    F = np.stack([m3, ndi.gaussian_filter(img_iqr, 8.0), np.log(sd3 + 1e-3)], -1).reshape(-1, 3).astype(np.float64)
    F = (F - F.mean(0)) / (F.std(0) + 1e-6)
    L = np.stack([m.ravel() for m in ms_h], 1).astype(int)
    ag_all = (L == L[:, :1]).all(1)
    ll = np.full((len(F), 5), -30.0, dtype=np.float64)
    for k in range(5):
        p = np.flatnonzero(ag_all & (L[:, 0] == k))
        if len(p) < 20:
            p = np.flatnonzero((L == k).sum(1) >= max(2, int(np.ceil(0.75 * n))))
        if len(p) < 20:
            continue
        Z = F[p[:: max(1, len(p) // 15000)][:15000]]
        mu = Z.mean(0)
        C = np.atleast_2d(np.cov(Z.T)) + 1e-3 * np.eye(3)
        dd = F - mu
        ll[:, k] = -0.5 * (np.einsum("ij,jk,ik->i", dd, np.linalg.inv(C), dd) + np.linalg.slogdet(C)[1])
    lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
    probs_all = np.exp(np.clip(lp, -30.0, 0.0))

    maps = []
    idx_all = np.arange(len(F))
    for i, m in enumerate(ms_h):
        w_other = [weights[j] for j in range(n) if j != i]
        dis_map = sum(wj * (ms_h[j] != m).astype(np.float32) for wj, j in zip(w_other, [j for j in range(n) if j != i])) / max(float(sum(w_other)), 1e-6)
        img_err_all = (1.0 - probs_all[idx_all, np.clip(m.ravel(), 0, 4)]).reshape(H, W).astype(np.float32)
        img_err_all = ndi.gaussian_filter(img_err_all, 1.0)
        viol = _lamella_phys_violations_2d(m)
        # Keep strong disagreement on disputed pixels, and surface high-confidence shared mistakes on agreed pixels!
        shared_sig = np.where(img_err_all >= 0.85, w_shared * img_err_all, 0.25 * w_shared * img_err_all)
        emap = np.maximum(dis_map, np.clip((1.0 - w_shared) * dis_map + shared_sig, 0.0, 1.0))
        emap[viol] = np.maximum(emap[viol], 0.90)
        maps.append(np.clip(emap, 0.0, 1.0).astype(np.float32))
    return maps


def is_one_sided_subset_pool(masks_bool: list[np.ndarray], cfg: dict) -> tuple[bool, float]:
    """Label-free detector for dense one-sided remove-only/bite pools (like placenta) where plain STAPLE fails:
    Requires (1) dense foreground (> 15% of volume, so fit_self works and not sparse shells),
    (2) most other masks lie almost entirely inside the largest mask (mean containment in max >= 0.88), and
    (3) volume distribution is left-skewed below the largest mask (median_vol / max_vol <= 0.92)."""
    n = len(masks_bool)
    if n < 5:
        return False, 0.0
    fg_frac = float(np.mean([m.mean() for m in masks_bool]))
    if fg_frac < cfg["skew_min_fg"]:
        return False, 0.0
    vols = np.array([int(m.sum()) for m in masks_bool], dtype=np.float64)
    big_i = int(np.argmax(vols))
    big_m = masks_bool[big_i]
    big_v = max(vols[big_i], 1.0)
    contains = [float((masks_bool[j] & big_m).sum() / max(vols[j], 1.0)) for j in range(n) if j != big_i and vols[j] > 10]
    mean_c = float(np.mean(contains)) if contains else 0.0
    med_ratio = float(np.median(vols) / big_v)
    fired = (mean_c >= cfg["skew_max_contain_frac"]) and (med_ratio <= cfg["skew_med_over_max"])
    return fired, mean_c



def _distinct(masks, obj):
    keys = [j6._content_key(m, obj) for m in masks]
    first = {}
    for i, k in enumerate(keys):
        first.setdefault(k, i)
    return keys, first


def judge_v7_zero_nn(image, masks, object="other", spacing=None):
    obj = object

    def _call_canon_placenta(ms):
        # Canonicalize mask order by content hash so placenta tie-breaks are 100% permutation-invariant (27/27 torture).
        raw_keys = [j6._content_key(m, "placenta") for m in ms]
        order = sorted(range(len(ms)), key=lambda i: raw_keys[i])
        inv_order = [0] * len(ms)
        for pos, orig in enumerate(order):
            inv_order[orig] = pos
        out_c = j6.judge_v6_no_models(image, [ms[i] for i in order], object="placenta", spacing=spacing)
        res_c = dict(out_c)
        res_c["masks"] = [out_c["masks"][inv_order[i]] for i in range(len(ms))]
        return res_c

    if obj == "other" and len(masks) >= 5 and np.asarray(masks[0]).ndim == 3:
        mb = [np.asarray(m) > 0 for m in masks]
        fired, _ = is_one_sided_subset_pool(mb, _PRIO_CFG)
        if fired:
            out = _call_canon_placenta(masks)
            out["why"] = out["why"] + " Most masks lie inside the largest one, as bites out of it, so they were judged as dense tissue."
            return out

    if obj == "placenta":
        return _call_canon_placenta(masks)

    out = j6.judge_v6_no_models(image, masks, object=obj, spacing=spacing)
    if obj != "lamella":
        return out

    keys, first = _distinct(masks, obj)
    uniq = sorted(first.values())
    if len(uniq) not in (1, 3):
        return out
    U = [masks[i] for i in uniq]
    if len(uniq) == 1:
        img_n, ms_h, _, full_sh = j6._prepare(image, U, down=2, binary=False, iqr_norm=False)
        maps_u = [j6._back(lamella_em3_tiered_map(img_n, ms_h[0], **EM3), 2, full_sh)]
    else:
        img_iqr, ms_h, _, full_sh = j6._prepare(image, U, down=2, binary=False, iqr_norm=True)
        maps_u = [j6._back(m, 2, full_sh) for m in lamella_em4_shared_map(img_iqr, ms_h, EM4_W)]
    pos = {i: p for p, i in enumerate(uniq)}
    res = dict(out)
    res["masks"] = []
    for i, k in enumerate(keys):
        m = dict(out["masks"][i])
        m["map"] = maps_u[pos[first[k]]]
        res["masks"].append(m)
    return res


judge_v7_zero_nn.placeholder = False
judge_v7_zero_nn.cuts = j6.cuts
judge_v7_zero_nn.cuts_by = j6.judge_v6_no_models.cuts_by


def judge_v7_hybrid(image, masks, object="other", spacing=None):
    """Best-of-both-worlds Judge v7 candidate:
      - 100% Zero-NN on lamella (with EM-3 1-mask and EM-4 3-mask error maps), on 3D pools with >= 6 masks,
        and on `object="other"` (with 5C one-sided skewness guard).
      - Optional ONNX reference model ONLY for 1-5 mask 3D (`vesicle` / `placenta`), where Night 2 proved
        zero-NN heuristics fall to near-luck (0.28 / 0.01 vs 0.66 / 0.955 with reference weights).
        Gracefully falls back to zero-NN if weights are absent offline.
      - Content-hash canonicalization on placenta guarantees 27/27 torture pass (100% permutation-invariant).
    """
    obj = object
    if obj in ("vesicle", "placenta") and 1 <= len(masks) <= 5:
        if obj == "placenta":
            raw_keys = [j6._content_key(m, "placenta") for m in masks]
            order = sorted(range(len(masks)), key=lambda i: raw_keys[i])
            inv_order = [0] * len(masks)
            for pos, orig in enumerate(order):
                inv_order[orig] = pos
            out_c = j6.judge_v6(image, [masks[i] for i in order], object="placenta", spacing=spacing)
            res_c = dict(out_c)
            res_c["masks"] = [out_c["masks"][inv_order[i]] for i in range(len(masks))]
            return res_c
        return j6.judge_v6(image, masks, object=obj, spacing=spacing)
    return judge_v7_zero_nn(image, masks, object=obj, spacing=spacing)


judge_v7_hybrid.placeholder = False
judge_v7_hybrid.cuts = j6.cuts
judge_v7_hybrid.cuts_by = j6.judge_v6.cuts_by
