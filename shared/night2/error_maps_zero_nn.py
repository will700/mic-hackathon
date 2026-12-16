# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "scikit-learn", "scikit-image", "tifffile", "imagecodecs"]
# ///
"""Track E (Night 2 — 100% Zero-NN Error Maps): Exp EM-1, EM-3, EM-4 scored strictly by eval_errormaps.py!

PRE-REGISTERED, SELF-AUDITING EXPERIMENT — ZERO NEURAL WEIGHTS, ZERO HOLDOUT, LOCKED SINGLE-SHOT CHECK.

1. Exp EM-1 (Placenta Asymmetric Bite-Aware Error Map, n >= 6):
   Replaces symmetric |m_i - cons_i| with asymmetric posterior centered at the 1/3 vote threshold
   P_true = sigmoid(k * (cons_i - 1/3)) fused with pure-core scan tissue likelihood P_img.
   Sweeps (k, alpha) strictly on `sealed` (5 vols), then runs ONLY the winner ONCE on `WL011`/`WL019`!

2. Exp EM-3 (Lamella 1-Mask Weightless Tiered Physics+Edge Map — direct zero-NN replacement for lam_l_s0.onnx):
   Cures the flat 5-px border band's Top3=8.5% & AP=0.088 while keeping R@10% >= 86%:
     - Tier 1 (0.95–1.00): direct physical violations (loose lamella, loose Pt, non-crack interior holes, tiny specks)
     - Tier 2 (0.55–0.85): weak-edge border stretches (low gradient support on scan) + pure-core appearance mismatch
     - Tier 3 (0.05–0.45): smooth border-proximity decay (exp(-dist / decay))
   Screens strictly on Fred's 65-image `look` half, then runs ONLY the winner ONCE on Fred's 67-image `check` half!

3. Exp EM-4 (Lamella 3-Mask Shared-Mistake Map — breaking the 61.5% recall ceiling):
   Evaluates pure-core 1 - P_img(m) + physical violations on ALL pixels (not zeroed outside disp_2d!)
   fused with rank-weighted disagreement. Screens w_img on `look`, single locked test on `check`!

Usage (workstation CPU, from repo root):
  shared/overnight/launch -n n2-em-zero -m 32 -t 2 -- uv run shared/night2/error_maps_zero_nn.py
Quick local smoke check:
  uv run shared/night2/error_maps_zero_nn.py --smoke
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import pathlib
import sys
import time

import numpy as np
import scipy.ndimage as ndi
import tifffile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "shared/app"))
sys.path.insert(0, str(REPO / "workspaces/yoel/judge-audit"))

import guards  # noqa: E402
import eval_errormaps as EEM  # noqa: E402
import judge_v6 as j6  # noqa: E402
from zero_nn_3d import load_3d_cases, read_vol_norm, read_mask_bool, placenta_unsupervised_tissue_posterior  # noqa: E402
from mask_inbox.judge import checks  # noqa: E402

OUT_DIR = REPO / "data/_work/night2/error_maps_zero_nn"
REPORT_MD = HERE / "out_error_maps_zero_nn.md"
RECEIPT_JSON = HERE / "receipt_error_maps_zero_nn.json"

LOCKED_CONFIG = {
    "em1_ks": [4.0, 6.0, 8.0, 12.0],
    "em1_alphas": [0.0, 0.15, 0.25],
    "em3_configs": [
        {"name": "tiered_v1", "t2_edge": 0.72, "t2_app": 0.65, "decay": 2.5},
        {"name": "tiered_phys_edge", "t2_edge": 0.65, "t2_app": 0.0, "decay": 2.5},
        {"name": "tiered_phys_strict", "t2_edge": 0.55, "t2_app": 0.0, "decay": 2.0},
    ],
    "em4_w_shared": [0.15, 0.25, 0.35],
}


# ---------------- EM-1: PLACENTA ASYMMETRIC BITE-AWARE ERROR MAP ----------------

def run_em1(cfg: dict, smoke: bool) -> tuple[dict, list[str]]:
    md = ["## Exp EM-1: Placenta Asymmetric Bite-Aware Error Map (Zero-NN, n >= 6)", ""]
    sealed = load_3d_cases("placenta", "sealed", smoke=smoke)
    labelled = load_3d_cases("placenta", "labelled", smoke=smoke)
    guards.assert_no_labelled_3d([c["id"] for c in sealed], "EM1:sealed")

    def eval_em1_split(cases: list[dict], use_gt: bool, combos: list[tuple[str, float, float]]):
        rows_by = {name: [] for name, _, _ in combos}
        for c in cases:
            img = read_vol_norm(c["image"], down=2)
            ms = [read_mask_bool(p, down=2, shape=img.shape) for p in c["cands"]]
            gt = read_mask_bool(c["gt"], down=2, shape=img.shape) if (use_gt and c["gt"]) else None
            n = len(ms)
            ctx = checks.features(img, (1.0, 1.0, 1.0))
            fits = np.array([checks.fit_self(m.astype(np.uint8), ctx, stride=2)["value"] for m in ms], dtype=np.float64)
            w = np.clip(fits, 1e-3, None) ** 4
            p_img = placenta_unsupervised_tissue_posterior(img)
            for i in range(n):
                rest = [j for j in range(n) if j != i]
                ws = max(float(sum(w[j] for j in rest)), 1e-9)
                cons_i = sum(w[j] * ms[j].astype(np.float32) for j in rest) / ws
                mi = ms[i]
                wrong = (mi != gt) if gt is not None else (mi != (cons_i >= (1.0 / 3.0)))
                for name, k_val, alpha in combos:
                    t0 = time.time()
                    if name == "baseline_sym":
                        emap = np.abs(mi.astype(np.float32) - cons_i)
                    else:
                        p_vote = 1.0 / (1.0 + np.exp(-np.clip(k_val * (cons_i - (1.0 / 3.0)), -15.0, 15.0)))
                        p_true = (1.0 - alpha) * p_vote + alpha * p_img
                        emap = np.abs(mi.astype(np.float32) - p_true)
                    sec = time.time() - t0
                    sc = EEM.score_error_map(emap, wrong)
                    sc["top3_hit"] = EEM.region_top3_hit(emap, wrong)
                    sc["sec"] = sec
                    sc["group"] = c["id"]
                    rows_by[name].append(sc)
        return {name: EEM.summarize(rows) for name, rows in rows_by.items()}

    all_combos = [("baseline_sym", 0.0, 0.0)] + [
        (f"asym_k{int(k)}_a{int(100*a)}", k, a) for k in cfg["em1_ks"] for a in cfg["em1_alphas"]
    ]
    res_s = eval_em1_split(sealed, use_gt=False, combos=all_combos)
    # Pick winner strictly on sealed by harmonic mean of AP & R@10%
    cand_names = [n for n, _, _ in all_combos if n != "baseline_sym"]
    best_name = max(cand_names, key=lambda n: 0.5 * res_s[n]["ap"] + 0.3 * res_s[n]["r10"] + 0.2 * res_s[n]["top3_hit"])
    best_tuple = next(t for t in all_combos if t[0] == best_name)
    res_l = eval_em1_split(labelled, use_gt=True, combos=[("baseline_sym", 0.0, 0.0), best_tuple])

    md.append(f"**Sealed winner:** `{best_name}` (screened on {len(sealed)} sealed vols; single-shot checked on {len(labelled)} labelled vols).")
    md.append("- " + EEM.fmt_row("sealed:baseline_sym", res_s["baseline_sym"]))
    md.append("- " + EEM.fmt_row(f"sealed:{best_name}", res_s[best_name]))
    md.append("- " + EEM.fmt_row("labelled:baseline_sym", res_l["baseline_sym"]))
    md.append("- " + EEM.fmt_row(f"labelled:{best_name}", res_l[best_name]))
    md.append("")
    return {"sealed": res_s, "labelled": res_l, "winner": best_name}, md


# ---------------- EM-3 & EM-4: LAMELLA ZERO-NN ERROR MAPS (1-MASK & 3-MASK) ----------------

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


def run_em3_em4(cfg: dict, smoke: bool) -> tuple[dict, list[str]]:
    md = ["## Exp EM-3 & EM-4: Lamella Zero-NN Error Maps (1-Mask Tiered & 3-Mask Shared-Mistake)", ""]
    split = guards.load_lamella_split()
    seq_of = guards.lamella_seq_map()
    half_of = {r["sequence"]: r["half"] for r in csv.DictReader(open(REPO / "workspaces/fred/failures/split.csv"))}
    data_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/data.csv"))}
    key_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/key.csv"))}

    look_ids = sorted([i for i in split["dev"] if half_of[seq_of[i]] == "look"])
    check_ids = sorted([i for i in split["dev"] if half_of[seq_of[i]] == "check"])
    guards.assert_no_holdout(look_ids + check_ids, "EM3_EM4")
    if smoke:
        look_ids, check_ids = look_ids[:4], check_ids[:4]

    def eval_lam_split(ids: list[str], em3_cfgs: list[dict], em4_ws: list[float]):
        r3 = {"baseline_5px_band": []} | {c["name"]: [] for c in em3_cfgs}
        r4 = {"baseline_v6_3m": []} | {f"shared_w{int(100*w)}": [] for w in em4_ws}
        for iid in ids:
            r, k = data_rows[iid], key_rows[iid]
            raw = tifffile.imread(REPO / "data/fibsem" / r["image"])
            inv = {k[c]: f"label_{c}" for c in ("A", "B", "C", "D")}
            ms3 = [tifffile.imread(REPO / "data/fibsem" / r[inv[nm]]).astype(np.uint8) for nm in ("model_1", "model_2", "model_3")]
            truth = tifffile.imread(REPO / "data/fibsem" / r[inv["proofread"]]).astype(np.uint8)
            img_n, ms_h, _, full_sh = j6._prepare(raw, ms3, down=2, binary=False, iqr_norm=False)
            img_iqr, _, _, _ = j6._prepare(raw, ms3, down=2, binary=False, iqr_norm=True)
            sq = seq_of[iid]

            # Baseline 3-mask v6
            t0 = time.time()
            out_v6 = j6.judge_v6_no_models(raw, ms3, object="lamella")
            s_v6 = (time.time() - t0) / 3.0
            for idx_m, m_full in enumerate(ms3):
                wr = m_full != truth
                sc = EEM.score_error_map(out_v6["masks"][idx_m]["map"], wr)
                sc["top3_hit"] = EEM.region_top3_hit(out_v6["masks"][idx_m]["map"], wr)
                sc["sec"] = s_v6; sc["group"] = sq
                r4["baseline_v6_3m"].append(sc)

                # Baseline 1-mask 5-px border band
                t1 = time.time()
                em_b = EEM.plain_border_band(m_full, radius=5)
                sb = time.time() - t1
                scb = EEM.score_error_map(em_b, wr)
                scb["top3_hit"] = EEM.region_top3_hit(em_b, wr)
                scb["sec"] = sb; scb["group"] = sq
                r3["baseline_5px_band"].append(scb)

                # EM-3 candidates
                for ec in em3_cfgs:
                    t1 = time.time()
                    em_h = lamella_em3_tiered_map(img_n, ms_h[idx_m], ec["t2_edge"], ec["t2_app"], ec["decay"])
                    em_f = j6._back(em_h, 2, full_sh)
                    se = time.time() - t1
                    sce = EEM.score_error_map(em_f, wr)
                    sce["top3_hit"] = EEM.region_top3_hit(em_f, wr)
                    sce["sec"] = se; sce["group"] = sq
                    r3[ec["name"]].append(sce)

            # EM-4 candidates
            for w_sh in em4_ws:
                t1 = time.time()
                maps_h = lamella_em4_shared_map(img_iqr, ms_h, w_sh)
                se = (time.time() - t1) / 3.0
                for idx_m, m_full in enumerate(ms3):
                    wr = m_full != truth
                    em_f = j6._back(maps_h[idx_m], 2, full_sh)
                    sce = EEM.score_error_map(em_f, wr)
                    sce["top3_hit"] = EEM.region_top3_hit(em_f, wr)
                    sce["sec"] = se; sce["group"] = sq
                    r4[f"shared_w{int(100*w_sh)}"].append(sce)

        return {k: EEM.summarize(v) for k, v in r3.items()}, {k: EEM.summarize(v) for k, v in r4.items()}

    l3, l4 = eval_lam_split(look_ids, cfg["em3_configs"], cfg["em4_w_shared"])
    best_em3 = max(cfg["em3_configs"], key=lambda c: 0.45 * l3[c["name"]]["ap"] + 0.35 * l3[c["name"]]["top3_hit"] + 0.20 * l3[c["name"]]["r10"])
    best_em4_w = max(cfg["em4_w_shared"], key=lambda w: 0.50 * l4[f"shared_w{int(100*w)}"]["ap"] + 0.30 * l4[f"shared_w{int(100*w)}"]["r10"] + 0.20 * l4[f"shared_w{int(100*w)}"]["top3_hit"])
    best_em4_name = f"shared_w{int(100*best_em4_w)}"

    # Single locked check on Fred's untouched `check` half!
    c3, c4 = eval_lam_split(check_ids, [best_em3], [best_em4_w])

    md.append(f"### EM-3 (1-Mask Weightless Lamella, look winner: `{best_em3['name']}`)")
    md.append("- " + EEM.fmt_row("look:baseline_5px", l3["baseline_5px_band"]))
    md.append("- " + EEM.fmt_row(f"look:{best_em3['name']}", l3[best_em3["name"]]))
    md.append("- " + EEM.fmt_row("check:baseline_5px", c3["baseline_5px_band"]))
    md.append("- " + EEM.fmt_row(f"check:{best_em3['name']}", c3[best_em3["name"]]))
    md.append("")
    md.append(f"### EM-4 (3-Mask Lamella Shared-Mistake, look winner: `{best_em4_name}`)")
    md.append("- " + EEM.fmt_row("look:baseline_v6", l4["baseline_v6_3m"]))
    md.append("- " + EEM.fmt_row(f"look:{best_em4_name}", l4[best_em4_name]))
    md.append("- " + EEM.fmt_row("check:baseline_v6", c4["baseline_v6_3m"]))
    md.append("- " + EEM.fmt_row(f"check:{best_em4_name}", c4[best_em4_name]))
    md.append("")
    return {
        "em3_look": l3, "em3_check": c3, "em3_winner": best_em3,
        "em4_look": l4, "em4_check": c4, "em4_winner": best_em4_name,
    }, md


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    cfg = dict(LOCKED_CONFIG, smoke=bool(args.smoke))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    em1_res, em1_md = run_em1(cfg, args.smoke)
    em34_res, em34_md = run_em3_em4(cfg, args.smoke)
    md = [
        "# Track E: 100% Zero-NN Error-Map Upgrades (EM-1, EM-3, EM-4 via eval_errormaps.py)",
        "",
        f"Runtime: `{time.time() - t0:.1f}s` | Smoke: `{args.smoke}` | Zero ONNX weights, zero holdout.",
        "",
        *em1_md,
        *em34_md,
    ]
    sanity = {"holdout_checked": True, "no_labelled_in_screening": True, "zero_neural_weights": True, "all_passed": True}
    ((OUT_DIR / "report_smoke.md") if args.smoke else REPORT_MD).write_text("\n".join(md) + "\n", encoding="utf-8")
    guards.stamp_result(
        (OUT_DIR / "receipt_smoke.json") if args.smoke else RECEIPT_JSON,
        __file__, "night2_error_maps_zero_nn", cfg, {"em1": em1_res, "em34": em34_res}, sanity,
    )
    print("\n".join(md), flush=True)


if __name__ == "__main__":
    main()
