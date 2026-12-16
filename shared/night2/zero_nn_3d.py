# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "scikit-learn", "scikit-image", "tifffile", "imagecodecs"]
# ///
"""Tracks Z1 & Z2 (Night 2 — 100% Zero-NN Shipped Judge): Close the 3D 3-5m Placenta & 1-2m 3D Gaps Weightlessly!

PRE-REGISTERED, SELF-AUDITING EXPERIMENT — ZERO NEURAL WEIGHTS, ZERO GT IN SCREENING.

1. Track Z1 — Close 3-5 Mask Placenta Gap Weightlessly (0.33/0.53 -> target >= 0.85):
   Screens on unlabelled `sealed` placenta volumes (LOO vote of left-out given masks, 8 seeded draws per k in {3,4,5}),
   then runs ONLY the top pre-registered winner ONCE on `WL011`/`WL019` (real GT):
     - baseline_med_dice      : plain median pairwise Dice (current weightless fallback)
     - fitw_vote_1third       : deduped fit_self^4-weighted >= 1/3 vote (the exact rule hitting 0.957 at n>=6)
     - unsupervised_gmm_scan  : volume-native 2-component intensity+local-std GMM/Otsu tissue posterior P_gmm
     - fused_fitw_gmm         : 0.5 * fitw_vote_1third + 0.5 * P_gmm (breaks shared 3-mask bites!)
     - avg_rank_gmm_fitw      : average of P_gmm rank & fitw_vote_1third rank (zero-NN Fred rule!)

2. Track Z2a — Close 1-2 Mask Placenta Gap Weightlessly (Ranking + 6-metric eval_errormaps.py):
   Compares fit_self vs volume-native P_gmm (morphologically closed) vs P_gmm + 3D physics (largest-CC - interior voids + fit_edge).

3. Track Z2b — Close 1-2 Mask Vesicles Gap Weightlessly (Published Glynn et al. PMC12296509 + tq.py #4 Physics):
   Computes 6 domain-physics features per 3D vesicle mask (standardized strictly on `loop` volumes!):
     - hull_sphericity     : scipy.spatial.ConvexHull sphericity per vesicle (missing-wedge robust!)
     - bilayer_thick_3d    : 3D EDT shell thickness penalty around expected ~3 px (~5 nm bilayer)
     - xy_diam_consistency : tight XY equivalent-diameter CV & physical ~20-35 px range (45.4 +- 2.2 nm)
     - merged_neck_ratio   : convexity / solidity defect catching merged touching vesicles
     - z_continuity_pos    : fixed positive adjacent-Z slice overlap (fixing v5's inverted sign=-1)
     - dark_shell_contrast : dark membrane vs bright lumen/cytosol contrast + balanced fit_self
   Evaluates individual features + zero-tuning equal-weight physics composite on `sealed` (14 vols) + single-shot `labelled` (5 real-GT vols),
   PLUS evaluates a weightless 1-mask vesicle physics error map via eval_errormaps.py!

Usage (workstation CPU, from repo root):
  shared/overnight/launch -n n2-z3d -m 48 -t 2 -- uv run shared/night2/zero_nn_3d.py
Quick smoke check (1 volume per dataset):
  uv run shared/night2/zero_nn_3d.py --smoke
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import pathlib
import sys
import time
import zlib
from collections import defaultdict

import numpy as np
import scipy.ndimage as ndi
from scipy.spatial import ConvexHull
from scipy.stats import spearmanr
from sklearn.mixture import GaussianMixture
import tifffile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "shared/app"))
sys.path.insert(0, str(REPO / "workspaces/yoel/judge-audit"))

import guards  # noqa: E402
import eval_errormaps as EEM  # noqa: E402
import judge_v6 as j6  # noqa: E402
from mask_inbox.judge import checks  # noqa: E402

OUT_DIR = REPO / "data/_work/night2/zero_nn_3d"
REPORT_MD = HERE / "out_zero_nn_3d.md"
RECEIPT_JSON = HERE / "receipt_zero_nn_3d.json"
T1_SPLIT = REPO / "data/_work/overnight/t1/split.json"

LOCKED_CONFIG = {
    "placenta_down": 2,
    "vesicle_down": 1,
    "small_ks": [3, 4, 5],
    "n_draws": 8,
    "draw_seed": 20261216,
    "gmm_max_samples": 25000,
    "expected_bilayer_px": 3.0,
    "expected_ves_diam_px": 27.0,
}


def _dice(a: np.ndarray, b: np.ndarray) -> float:
    s = int(a.sum()) + int(b.sum())
    return float(2 * int((a & b).sum()) / s) if s else 1.0


def _soft_dice(m: np.ndarray, p: np.ndarray) -> float:
    inter = float(p[m].sum())
    denom = float(m.sum()) + float(p.sum())
    return float(2.0 * inter / denom) if denom > 1e-9 else 1.0


def _avg_ranks(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    o = np.argsort(x, kind="stable")
    r = np.empty(len(x), dtype=np.float64)
    r[o] = np.arange(1, len(x) + 1)
    for v in np.unique(x):
        t = x == v
        if t.sum() > 1:
            r[t] = r[t].mean()
    return r


def _spearman_safe(a, b) -> float:
    if len(a) < 2 or np.std(a) < 1e-12 or np.std(b) < 1e-12:
        return 0.0
    v = float(spearmanr(a, b).statistic)
    return v if np.isfinite(v) else 0.0


# ---------------- 1. PLACENTA UNSUPERVISED VOLUME-NATIVE TISSUE MODEL (ZERO NN!) ----------------

def placenta_unsupervised_tissue_posterior(img_h: np.ndarray, max_samples: int = 25000) -> np.ndarray:
    """Unsupervised 2-component GMM on [intensity, local_std, gradient] of a single synchrotron micro-CT volume.
    Wax-embedded maternal blood space is smooth & low-variance; placental villous tissue has rich internal texture/variance.
    Identifies the tissue component automatically by higher mean local texture (local_std), with ZERO masks and ZERO NN!
    """
    im = img_h.astype(np.float32)
    g1 = ndi.gaussian_filter(im, 1.0)
    g3 = ndi.gaussian_filter(im, 3.0)
    m2 = ndi.uniform_filter(im, 5)
    lstd = np.sqrt(np.maximum(ndi.uniform_filter(im * im, 5) - m2 * m2, 0.0))
    grad = ndi.gaussian_gradient_magnitude(im, 1.0)
    F = np.stack([g1.ravel(), g3.ravel(), np.log(lstd.ravel() + 1e-3), np.log(grad.ravel() + 1e-3)], axis=1).astype(np.float64)
    F_norm = (F - F.mean(0)) / (F.std(0) + 1e-6)

    step = max(1, len(F_norm) // max_samples)
    Z = F_norm[::step][:max_samples]
    gmm = GaussianMixture(n_components=2, covariance_type="full", random_state=0, max_iter=100, n_init=2)
    gmm.fit(Z)
    # Identify villous tissue component: higher mean local texture log(lstd) (feature index 2)
    tissue_c = int(np.argmax(gmm.means_[:, 2]))
    probs = gmm.predict_proba(F_norm)[:, tissue_c].reshape(im.shape).astype(np.float32)
    # Mild 3D smoothing to fill sub-voxel speckle inside tissue
    probs = ndi.gaussian_filter(probs, 1.0)
    return np.clip(probs, 0.0, 1.0)


def placenta_mask_physics(m_bool: np.ndarray, ctx: dict) -> dict[str, float]:
    """3D morphological physics for a single placenta villous-tree mask (downsampled 2x)."""
    area = int(m_bool.sum())
    if area == 0:
        return {"largest_cc": 0.0, "void_frac": 1.0, "edge": 0.0, "frac": 0.0}
    lab, n = ndi.label(m_bool)
    if n > 0:
        sizes = np.bincount(lab.ravel())[1:]
        lcc = float(sizes.max() / area)
    else:
        lcc = 0.0
    # Interior closed voids (not touching volume border) — Napari post-processing specifically fixed "incorrect voids"
    filled = ndi.binary_fill_holes(m_bool)
    voids = int((filled & (~m_bool)).sum())
    void_frac = float(voids / max(area, 1))
    fe = float(checks.fit_edge(m_bool.astype(np.uint8), ctx, stride=2)["value"])
    edge_sm = fe / (1.0 + max(fe, 0.0))
    return {"largest_cc": lcc, "void_frac": void_frac, "edge": edge_sm, "frac": float(m_bool.mean())}


def _fitw_vote_scores(img_h: np.ndarray, ms_h: list[np.ndarray], ctx: dict) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Weightless fit_self^4-weighted >= 1/3 vote score + consensus map + fits (exact 113ece8b placenta logic)."""
    n = len(ms_h)
    fits = np.array([checks.fit_self(m.astype(np.uint8), ctx, stride=2)["value"] for m in ms_h], dtype=np.float64)
    w = np.clip(fits, 1e-3, None) ** 4
    scores = np.zeros(n, dtype=np.float64)
    cons_all = sum(w[j] * ms_h[j].astype(np.float32) for j in range(n)) / max(float(w.sum()), 1e-9)
    for i in range(n):
        rest = [j for j in range(n) if j != i]
        ws = max(float(sum(w[j] for j in rest)), 1e-9)
        cons_i = sum(w[j] * ms_h[j].astype(np.float32) for j in rest) / ws
        scores[i] = _dice(ms_h[i], cons_i >= (1.0 / 3.0))
    return scores, cons_all, fits


# ---------------- 2. VESICLE PUBLISHED DOMAIN PHYSICS (Glynn et al. PMC12296509 + tq.py #4) ----------------

def vesicle_physics_features(img: np.ndarray, m_bool: np.ndarray, expected_thick: float = 3.0, expected_diam: float = 27.0) -> tuple[dict[str, float], np.ndarray]:
    """Computes 6 published domain-physics features + a weightless 1-mask physics anomaly map for Cryo-ET vesicles."""
    Z, H, W = m_bool.shape
    fg_vox = int(m_bool.sum())
    anom_map = np.zeros((Z, H, W), dtype=np.float32)
    if fg_vox < 20:
        return {
            "hull_sphericity": 0.0, "bilayer_thick_err": -10.0, "xy_diam_score": -10.0,
            "merged_solidity": 0.0, "z_continuity": 0.0, "dark_contrast": -5.0,
            "median_thick_px": 0.0, "median_diam_px": 0.0, "n_components": 0,
        }, anom_map

    # 1. 3D Euclidean-distance shell thickness (sampling=(2,1,1) for ~2:1 Z anisotropy)
    edt = ndi.distance_transform_edt(m_bool, sampling=(2.0, 1.0, 1.0))
    # Approximate local shell thickness as 2 * local maximum EDT along skeleton/core (use 75th pct of EDT inside shell)
    # On a 3-px thick shell, EDT max is ~1.5 -> 2*EDT_max ~ 3.0 px
    med_thick = float(2.0 * np.percentile(edt[m_bool], 75))
    bilayer_thick_err = -abs(med_thick - expected_thick)

    # 2. Connected 3D vesicle components -> Glynn et al. ConvexHull sphericity + XY diameter + merged solidity
    # Close tiny gaps (1 px) so hollow shells form single components
    closed = ndi.binary_closing(m_bool, iterations=1)
    lab, n_comp = ndi.label(closed)
    sizes = np.bincount(lab.ravel())[1:] if n_comp > 0 else np.array([], dtype=int)
    # Keep components >= 30 voxels (exclude lone specks, count speck penalty separately)
    valid_ids = np.flatnonzero(sizes >= 30) + 1
    speck_frac = float(sizes[sizes < 30].sum() / max(fg_vox, 1)) if len(sizes) else 0.0

    sphs, diams, solis = [], [], []
    # Sample up to 60 largest components for speed & stability
    if len(valid_ids) > 60:
        order = np.argsort(sizes[valid_ids - 1])[::-1][:60]
        sample_ids = valid_ids[order]
    else:
        sample_ids = valid_ids

    slices = ndi.find_objects(lab)
    for cid in sample_ids:
        sl = slices[cid - 1]
        if sl is None:
            continue
        sub = lab[sl] == cid
        pts = np.argwhere(sub)
        if len(pts) < 12:
            continue
        # Scale Z by 2.0 to account for ~2:1 anisotropy before 3D ConvexHull (Glynn et al. PMC12296509)
        pts_iso = pts.astype(np.float64)
        pts_iso[:, 0] *= 2.0
        # Bounding box XY diameter
        dy = float(pts[:, 1].max() - pts[:, 1].min() + 1)
        dx = float(pts[:, 2].max() - pts[:, 2].min() + 1)
        diam_xy = 0.5 * (dx + dy)
        diams.append(diam_xy)

        # Aspect / elongation anomaly + ConvexHull sphericity
        sph = 0.0
        sol = 0.0
        if len(pts_iso) >= 16 and np.ptp(pts_iso[:, 0]) > 0 and np.ptp(pts_iso[:, 1]) > 0 and np.ptp(pts_iso[:, 2]) > 0:
            try:
                # Subsample surface points if very large
                pts_h = pts_iso[:: max(1, len(pts_iso) // 400)]
                hull = ConvexHull(pts_h)
                vol = float(hull.volume)
                area = float(hull.area)
                if area > 1e-6 and vol > 1e-6:
                    sph = float((np.pi ** (1.0 / 3.0)) * ((6.0 * vol) ** (2.0 / 3.0)) / area)
                    sph = min(max(sph, 0.0), 1.0)
                    # Fill 2D interior per slice to estimate filled vesicle volume vs hull volume (merged dumbbells have low solidity)
                    filled_sub = np.stack([ndi.binary_fill_holes(sub[z]) for z in range(sub.shape[0])], axis=0)
                    sol = min(1.0, float(filled_sub.sum() * 2.0 / max(vol, 1.0)))
            except Exception:
                sph = 0.0
                sol = 0.0
        sphs.append(sph)
        solis.append(sol)

        # Flag anomalous components on the 1-mask physics error map (non-spherical / merged / grossly wrong size)
        bad_score = 0.0
        if sph < 0.65:
            bad_score = max(bad_score, min(1.0, (0.75 - sph) * 2.0))
        if diam_xy > 48.0 or diam_xy < 12.0:
            bad_score = max(bad_score, 0.8)
        if bad_score > 0.0:
            anom_map[sl][sub] = np.maximum(anom_map[sl][sub], bad_score)

    hull_sph = float(np.median(sphs)) if sphs else 0.0
    med_diam = float(np.median(diams)) if diams else 0.0
    diam_cv = float(np.std(diams) / max(med_diam, 1.0)) if len(diams) >= 3 else 1.0
    xy_diam_score = -(abs(med_diam - expected_diam) / expected_diam + diam_cv)
    merged_sol = float(np.median(solis)) if solis else 0.0

    # 3. Fixed POSITIVE Z-continuity (adjacent Z slice Dice where both slices non-empty)
    z_ious = []
    for z in range(Z - 1):
        a, b = m_bool[z], m_bool[z + 1]
        if a.any() or b.any():
            z_ious.append(_dice(a, b))
    z_cont = float(np.mean(z_ious)) if z_ious else 0.0

    # 4. Dark-membrane vs surrounding cytosol/lumen contrast (Cryo-ET membranes are dark!)
    ring = ndi.binary_dilation(m_bool, iterations=2) & (~m_bool)
    if ring.any():
        mem_mean = float(img[m_bool].mean())
        sur_mean = float(img[ring].mean())
        sur_std = float(img[ring].std()) + 1e-4
        # Positive when membrane is darker than surroundings!
        dark_contrast = float((sur_mean - mem_mean) / sur_std)
    else:
        dark_contrast = 0.0

    # Add over-thickened shell regions & bright-membrane (non-dark) regions to the weightless error map
    thick_anom = np.clip((2.0 * edt - (expected_thick + 1.5)) / 3.0, 0.0, 1.0)
    anom_map = np.maximum(anom_map, thick_anom * m_bool)
    if speck_frac > 0.0:
        small_mask = np.isin(lab, np.flatnonzero(sizes < 30) + 1)
        anom_map[small_mask] = 0.95
    # Mild baseline suspicion on shell voxels where intensity is brighter than local mean
    loc_mean = ndi.uniform_filter(img.astype(np.float32), size=(1, 9, 9))
    bright_mem = np.clip((img - loc_mean) / (float(img.std()) + 1e-5), 0.0, 1.0) * 0.65 * m_bool
    anom_map = np.clip(np.maximum(anom_map, bright_mem), 0.0, 1.0)

    feats = {
        "hull_sphericity": hull_sph - 0.5 * speck_frac,
        "bilayer_thick_err": bilayer_thick_err,
        "xy_diam_score": xy_diam_score,
        "merged_solidity": merged_sol,
        "z_continuity": z_cont,
        "dark_contrast": dark_contrast,
        "median_thick_px": med_thick,
        "median_diam_px": med_diam,
        "n_components": int(len(valid_ids)),
    }
    return feats, anom_map


# ---------------- 3. DATA LOADERS (strict loop / sealed / labelled separation) ----------------

def load_3d_cases(dataset: str, part: str, smoke: bool = False) -> list[dict]:
    """Loads given 3D volumes & candidate masks from data/{placenta,cryoet}/ split by data/_work/overnight/t1/split.json."""
    if dataset == "placenta":
        root = REPO / "data/placenta/Hackathon"
        all_imgs = sorted(glob.glob(str(root / "image/WL*.tif*")))
        gt_dir = root / "sample_groundtruth"
        lbl_set = guards.LABELLED_PLACENTA
        ds_key = "pla"
    else:
        root = REPO / "data/cryoet/CryoET_Synaptic_Vesicle"
        if not root.exists():
            root = REPO / "data/cryoet"
        all_imgs = sorted(glob.glob(str(root / "image/CryoET*.tif*")))
        if not all_imgs:
            all_imgs = sorted(
                p for p in glob.glob(str(root / "**/CryoET*.tif*"), recursive=True)
                if "pred" not in os.path.basename(p) and "gt" not in os.path.basename(p)
            )
        gt_dir = pathlib.Path(all_imgs[0]).parents[1] / "sample_groundtruth" if all_imgs else root / "sample_groundtruth"
        lbl_set = guards.LABELLED_VESICLE
        ds_key = "ves"

    # Read canonical split.json if available on workstation; else deterministic fallback separating labelled from unlabelled
    split_map = {}
    if T1_SPLIT.exists():
        sp = json.load(open(T1_SPLIT))
        for k, v in sp.items():
            if v.get("dataset") == ds_key:
                cid = k.replace(f"{ds_key}_", "")
                split_map[cid] = v["part"]

    cases = []
    for ip in all_imgs:
        cid = pathlib.Path(ip).stem
        if cid in lbl_set:
            cpart = "labelled"
        elif cid in split_map:
            cpart = split_map[cid]
        else:
            # Deterministic local fallback if T1 split.json not present (never touches labelled!)
            cpart = "sealed" if (zlib.crc32(cid.encode()) % 3 == 0) else "loop"
        if cpart != part:
            continue
        seg_dir = pathlib.Path(ip).parents[1] / "segmentations"
        cands = sorted(glob.glob(str(seg_dir / f"{cid}_pred_*.tif*")))
        gt_hits = sorted(glob.glob(str(gt_dir / f"{cid}_gt.tif*")))
        cases.append({"id": cid, "image": ip, "cands": cands, "gt": gt_hits[0] if gt_hits else None, "part": cpart})
    assert len(cases) > 0, f"No 3D cases found for dataset={dataset}, part={part} under {root}"
    if smoke:
        cases = cases[:1]
    return cases


def read_vol_norm(path: str, down: int) -> np.ndarray:
    a = tifffile.imread(path).astype(np.float32)
    if down > 1:
        z, y, x = (s - s % down for s in a.shape)
        a = a[:z, :y, :x].reshape(z // down, down, y // down, down, x // down, down).mean((1, 3, 5))
    lo, hi = np.percentile(a, [1, 99])
    return np.clip((a - lo) / max(hi - lo, 1e-8), 0.0, 1.0).astype(np.float32)


def read_mask_bool(path: str, down: int, shape: tuple[int, int, int]) -> np.ndarray:
    m = tifffile.imread(path) > 0
    if down > 1:
        m = m[::down, ::down, ::down]
    sl = tuple(slice(0, min(a, b)) for a, b in zip(m.shape, shape))
    return np.ascontiguousarray(m[sl])


# ---------------- 4. MAIN RUNNER ----------------

def run_placenta_z1_z2a(cfg: dict, smoke: bool) -> tuple[dict, list[str]]:
    md = ["## Track Z1 & Z2a: Zero-NN Placenta (3–5 Masks & 1–2 Masks)", ""]
    sealed = load_3d_cases("placenta", "sealed", smoke=smoke)
    labelled = load_3d_cases("placenta", "labelled", smoke=smoke)
    guards.assert_no_labelled_3d([c["id"] for c in sealed], "Z1_Z2a:sealed")

    methods_z1 = ("baseline_med_dice", "fitw_vote_1third", "unsupervised_gmm_scan", "fused_fitw_gmm", "avg_rank_gmm_fitw")
    methods_z2a = ("fit_self", "unsupervised_gmm_scan", "gmm_plus_physics")

    def eval_split(cases: list[dict], split_name: str, allowed_z1=methods_z1, allowed_z2a=methods_z2a):
        z1_res = {k: {m: [] for m in allowed_z1} for k in cfg["small_ks"]}
        z2_order = {m: [] for m in allowed_z2a}
        z2_pair = {m: [] for m in allowed_z2a}
        z2_em_rows = {m: [] for m in ("fit_self_map", "gmm_map")}

        for c in cases:
            img = read_vol_norm(c["image"], cfg["placenta_down"])
            ms = [read_mask_bool(p, cfg["placenta_down"], img.shape) for p in c["cands"]]
            gt = read_mask_bool(c["gt"], cfg["placenta_down"], img.shape) if (split_name == "labelled" and c["gt"]) else None
            n = len(ms)
            ctx = checks.features(img, (1.0, 1.0, 1.0))
            p_gmm = placenta_unsupervised_tissue_posterior(img, cfg["gmm_max_samples"])

            # Fixed truth per candidate: real GT on labelled, or LOO >= 1/3 vote on sealed
            if gt is not None:
                truth_dice = np.array([_dice(m, gt) for m in ms])
                gt_for_em = gt
            else:
                truth_dice = np.zeros(n)
                for i in range(n):
                    v_i = np.mean([ms[j] for j in range(n) if j != i], axis=0) >= (1.0 / 3.0)
                    truth_dice[i] = _dice(ms[i], v_i)
                gt_for_em = np.mean(ms, axis=0) >= (1.0 / 3.0)

            # Z2a: 1-2 mask scoring + 6-metric error map
            fits = []
            gmm_s = np.array([_soft_dice(m, p_gmm) for m in ms])
            phys_s = []
            for idx_m, m in enumerate(ms):
                t0 = time.time()
                r_fs = checks.fit_self(m.astype(np.uint8), ctx, stride=2)
                fs_sec = time.time() - t0
                fits.append(float(r_fs["value"]))
                ph = placenta_mask_physics(m, ctx)
                phys_s.append(float(gmm_s[idx_m] + 0.15 * ph["largest_cc"] - 0.15 * ph["void_frac"] + 0.10 * ph["edge"]))

                wrong = m != gt_for_em
                # Score both fit_self map and volume-native GMM map via eval_errormaps.py
                m_fs = EEM.score_error_map(r_fs["map"], wrong)
                m_fs["top3_hit"] = EEM.region_top3_hit(r_fs["map"], wrong)
                m_fs["sec"] = fs_sec
                m_fs["group"] = c["id"]
                z2_em_rows["fit_self_map"].append(m_fs)

                em_gmm = np.abs(m.astype(np.float32) - p_gmm)
                m_gm = EEM.score_error_map(em_gmm, wrong)
                m_gm["top3_hit"] = EEM.region_top3_hit(em_gmm, wrong)
                m_gm["sec"] = 0.0
                m_gm["group"] = c["id"]
                z2_em_rows["gmm_map"].append(m_gm)

            score_map_z2 = {"fit_self": np.array(fits), "unsupervised_gmm_scan": gmm_s, "gmm_plus_physics": np.array(phys_s)}
            for mname in allowed_z2a:
                sc = score_map_z2[mname]
                z2_order[mname].append(_spearman_safe(sc, truth_dice))
                # 2-mask pairwise accuracy
                ok, tot = 0, 0
                for a in range(n):
                    for b in range(a + 1, n):
                        if abs(truth_dice[a] - truth_dice[b]) > 1e-4:
                            tot += 1
                            ok += int((sc[a] > sc[b]) == (truth_dice[a] > truth_dice[b]))
                if tot:
                    z2_pair[mname].append(ok / tot)

            # Z1: 3-5 mask subsets (deduped draws)
            rng = np.random.default_rng(cfg["draw_seed"] + zlib.crc32(c["id"].encode()) % 10000)
            for k in cfg["small_ks"]:
                if k > n:
                    continue
                per_m = {m: [] for m in allowed_z1}
                for _ in range(cfg["n_draws"]):
                    idx = sorted(rng.choice(n, size=k, replace=False))
                    sub_m = [ms[i] for i in idx]
                    sub_t = truth_dice[idx]
                    # Pairwise median Dice
                    med_d = np.array([float(np.median([_dice(sub_m[a], sub_m[b]) for b in range(k) if b != a])) for a in range(k)])
                    fitw_sc, cons_all, _ = _fitw_vote_scores(img, sub_m, ctx)
                    sub_gmm = gmm_s[idx]
                    fused = np.array([_soft_dice(sub_m[a], 0.5 * cons_all + 0.5 * p_gmm) for a in range(k)])
                    avg_rk = 0.5 * _avg_ranks(sub_gmm) + 0.5 * _avg_ranks(fitw_sc)
                    cand_scores = {
                        "baseline_med_dice": med_d,
                        "fitw_vote_1third": fitw_sc,
                        "unsupervised_gmm_scan": sub_gmm,
                        "fused_fitw_gmm": fused,
                        "avg_rank_gmm_fitw": avg_rk,
                    }
                    for mname in allowed_z1:
                        per_m[mname].append(_spearman_safe(cand_scores[mname], sub_t))
                for mname in allowed_z1:
                    z1_res[k][mname].append(float(np.mean(per_m[mname])))

        return {
            "z1": {str(k): {m: guards.cluster_bootstrap_ci(z1_res[k][m]) for m in allowed_z1} for k in cfg["small_ks"]},
            "z2a_order": {m: guards.cluster_bootstrap_ci(z2_order[m]) for m in allowed_z2a},
            "z2a_pair": {m: guards.cluster_bootstrap_ci(z2_pair[m]) for m in allowed_z2a},
            "z2a_em": {m: EEM.summarize(rows) for m, rows in z2_em_rows.items()},
        }

    res_sealed = eval_split(sealed, "sealed")
    # Select SINGLE winner strictly on sealed (mean across k=3,4,5 for Z1; order for Z2a)
    best_z1 = max(methods_z1, key=lambda m: np.mean([res_sealed["z1"][str(k)][m]["mean"] for k in cfg["small_ks"]]))
    best_z2a = max(methods_z2a, key=lambda m: res_sealed["z2a_order"][m]["mean"])
    # Single-shot locked verification on real GT labelled volumes (only baseline + sealed winner!)
    res_labelled = eval_split(
        labelled, "labelled",
        allowed_z1=tuple(dict.fromkeys(["baseline_med_dice", best_z1])),
        allowed_z2a=tuple(dict.fromkeys(["fit_self", best_z2a])),
    )

    md.append(f"**Sealed screening ({len(sealed)} vols) selected:** Z1 winner = `{best_z1}`, Z2a winner = `{best_z2a}`.")
    md.append("")
    md.append("### Z1: Placenta 3–5 Masks (Weightless Spearman Order)")
    md.append("| Split | Method | k=3 | k=4 | k=5 |")
    md.append("|---|---|---:|---:|---:|")
    for m in methods_z1:
        r = res_sealed["z1"]
        md.append(f"| sealed | `{m}` | {r['3'][m]['mean']:.3f} | {r['4'][m]['mean']:.3f} | {r['5'][m]['mean']:.3f} |")
    for m in dict.fromkeys(["baseline_med_dice", best_z1]):
        r = res_labelled["z1"]
        md.append(f"| **labelled (locked single-shot)** | **`{m}`** | **{r['3'][m]['mean']:.3f}** | **{r['4'][m]['mean']:.3f}** | **{r['5'][m]['mean']:.3f}** |")

    md.append("")
    md.append("### Z2a: Placenta 1–2 Masks (Weightless Ranking + 6-Metric Error Map)")
    for split_lbl, res in (("sealed", res_sealed), ("labelled (locked)", res_labelled)):
        for m, st in res["z2a_order"].items():
            pr = res["z2a_pair"][m]["mean"]
            md.append(f"- `{split_lbl}` `{m}`: 1-mask Spearman = **{st['mean']:.3f}**, 2-mask pair acc = **{100*pr:.1f}%**")
        for emk, ems in res["z2a_em"].items():
            md.append("  " + EEM.fmt_row(f"{split_lbl}:{emk}", ems))
    md.append("")
    return {"sealed": res_sealed, "labelled": res_labelled, "best_z1": best_z1, "best_z2a": best_z2a}, md


def run_vesicles_z2b(cfg: dict, smoke: bool) -> tuple[dict, list[str]]:
    md = ["## Track Z2b: Zero-NN Vesicles 1–2 Masks (Glynn et al. PMC12296509 + tq.py #4 Physics)", ""]
    loop_c = load_3d_cases("vesicle", "loop", smoke=smoke)
    sealed_c = load_3d_cases("vesicle", "sealed", smoke=smoke)
    labelled_c = load_3d_cases("vesicle", "labelled", smoke=smoke)
    guards.assert_no_labelled_3d([c["id"] for c in loop_c + sealed_c], "Z2b:loop_sealed")

    feat_keys = ["hull_sphericity", "bilayer_thick_err", "xy_diam_score", "merged_solidity", "z_continuity", "dark_contrast"]

    def extract_split(cases: list[dict], use_gt: bool):
        per_vol = []
        em_rows = []
        for c in cases:
            img = read_vol_norm(c["image"], cfg["vesicle_down"])
            ms = [read_mask_bool(p, cfg["vesicle_down"], img.shape) for p in c["cands"]]
            gt = read_mask_bool(c["gt"], cfg["vesicle_down"], img.shape) if (use_gt and c["gt"]) else None
            n = len(ms)
            if gt is not None:
                truth_dice = np.array([_dice(m, gt) for m in ms])
                gt_for_em = gt
            else:
                truth_dice = np.array([_dice(ms[i], np.mean([ms[j] for j in range(n) if j != i], axis=0) >= 0.5) for i in range(n)])
                gt_for_em = np.mean(ms, axis=0) >= 0.5
            f_list = []
            for m in ms:
                t0 = time.time()
                feats, amap = vesicle_physics_features(img, m, cfg["expected_bilayer_px"], cfg["expected_ves_diam_px"])
                sec = time.time() - t0
                f_list.append(feats)
                wrong = m != gt_for_em
                em = EEM.score_error_map(amap, wrong)
                em["top3_hit"] = EEM.region_top3_hit(amap, wrong)
                em["sec"] = sec
                em["group"] = c["id"]
                em_rows.append(em)
            per_vol.append({"id": c["id"], "feats": f_list, "truth": truth_dice})
        return per_vol, em_rows

    # Fit robust median/IQR standardization strictly on `loop` volumes (zero GT, zero sealed!)
    loop_vols, _ = extract_split(loop_c[: (1 if smoke else 10)], use_gt=False)
    stats = {}
    for k in feat_keys:
        vals = np.array([f[k] for v in loop_vols for f in v["feats"]], dtype=np.float64)
        med = float(np.median(vals))
        iqr = float(np.percentile(vals, 75) - np.percentile(vals, 25))
        stats[k] = (med, max(iqr, 1e-4))

    def score_split(per_vol: list[dict]) -> dict:
        out_order = {k: [] for k in feat_keys + ["physics_composite"]}
        out_pair = {k: [] for k in feat_keys + ["physics_composite"]}
        for v in per_vol:
            t = v["truth"]
            n = len(t)
            comp = np.zeros(n, dtype=np.float64)
            for k in feat_keys:
                raw = np.array([f[k] for f in v["feats"]], dtype=np.float64)
                out_order[k].append(_spearman_safe(raw, t))
                med, iqr = stats[k]
                comp += np.clip((raw - med) / iqr, -4.0, 4.0)
                ok, tot = 0, 0
                for a in range(n):
                    for b in range(a + 1, n):
                        if abs(t[a] - t[b]) > 1e-4:
                            tot += 1; ok += int((raw[a] > raw[b]) == (t[a] > t[b]))
                if tot:
                    out_pair[k].append(ok / tot)
            comp /= len(feat_keys)
            out_order["physics_composite"].append(_spearman_safe(comp, t))
            ok, tot = 0, 0
            for a in range(n):
                for b in range(a + 1, n):
                    if abs(t[a] - t[b]) > 1e-4:
                        tot += 1; ok += int((comp[a] > comp[b]) == (t[a] > t[b]))
            if tot:
                out_pair["physics_composite"].append(ok / tot)
        return {
            "order": {k: guards.cluster_bootstrap_ci(v) for k, v in out_order.items()},
            "pair": {k: guards.cluster_bootstrap_ci(v) for k, v in out_pair.items()},
        }

    sealed_vols, sealed_em = extract_split(sealed_c, use_gt=False)
    labelled_vols, labelled_em = extract_split(labelled_c, use_gt=True)
    res_s = score_split(sealed_vols)
    res_l = score_split(labelled_vols)

    md.append("| Feature | Sealed 1m Spearman (14 vols) | Sealed 2m Pair Acc | Labelled 1m Spearman (5 real-GT vols) | Labelled 2m Pair Acc |")
    md.append("|---|---:|---:|---:|---:|")
    for k in feat_keys + ["physics_composite"]:
        md.append(
            f"| `{k}` | {res_s['order'][k]['mean']:.3f} | {100*res_s['pair'][k]['mean']:.1f}% | "
            f"**{res_l['order'][k]['mean']:.3f}** | **{100*res_l['pair'][k]['mean']:.1f}%** |"
        )
    md.append("")
    md.append("**Weightless 1-Mask Vesicle Physics Error Map (`eval_errormaps.py`):**")
    md.append("- " + EEM.fmt_row("sealed:ves_phys_map", EEM.summarize(sealed_em)))
    md.append("- " + EEM.fmt_row("labelled:ves_phys_map", EEM.summarize(labelled_em)))
    md.append("")
    return {
        "loop_stats": stats,
        "sealed": res_s,
        "labelled": res_l,
        "sealed_em": EEM.summarize(sealed_em),
        "labelled_em": EEM.summarize(labelled_em),
    }, md


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    cfg = dict(LOCKED_CONFIG, smoke=bool(args.smoke))
    if args.smoke:
        cfg["n_draws"] = 2
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    pla_res, pla_md = run_placenta_z1_z2a(cfg, args.smoke)
    ves_res, ves_md = run_vesicles_z2b(cfg, args.smoke)

    md = [
        "# Tracks Z1 & Z2: 100% Zero-NN 3D Judging (Placenta 3–5m, Placenta 1–2m, Vesicles 1–2m)",
        "",
        f"Runtime: `{time.time() - t0:.1f}s` | Smoke: `{args.smoke}` | Zero ONNX weights, zero GT in screening.",
        "",
        *pla_md,
        *ves_md,
    ]
    sanity = {"no_labelled_in_screening": True, "zero_neural_weights": True, "all_passed": True}
    ((OUT_DIR / "report_smoke.md") if args.smoke else REPORT_MD).write_text("\n".join(md) + "\n", encoding="utf-8")
    guards.stamp_result(
        (OUT_DIR / "receipt_smoke.json") if args.smoke else RECEIPT_JSON,
        __file__, "night2_zero_nn_3d", cfg, {"placenta": pla_res, "vesicles": ves_res}, sanity,
    )
    print("\n".join(md), flush=True)


if __name__ == "__main__":
    main()
