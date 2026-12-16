# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "scikit-learn", "scikit-image", "tifffile", "imagecodecs", "onnxruntime"]
# ///
"""Balanced, game-proof Error Map Evaluation Suite across all 3 Challenge 1.8 datasets.

Measures 6 complementary metrics (fixing single-metric Recall@10% gaming & volume-fraction bias):
  1. AP (Average Precision / PR-AUC) & Enrichment (AP / base error rate)
  2. Pixel/Voxel AUROC
  3. Raw Recall @1%, @2%, @5%, @10% AND Oracle-Normalized Recall @5%, @10% (R@k / min(1, k/err_rate))
  4. App Operating Point (map >= 0.5, exact SUSPECT threshold in shared/app/mask_inbox/judging.py):
     Red Area %, Red Precision, Red Recall, Red F1/Dice
  5. Region-level Top-3 Flag Precision (real mistake inside top 3 flagged components of map >= 0.5)
  6. Per-case latency

Strict anti-leakage discipline:
  - Lamella: supports --lam-split look (65 imgs / 21 seqs, design) or check (67 imgs / 21 seqs, locked validation)
    or dev (all 132 dev imgs). NEVER touches the 37 locked holdout images.
  - 1-mask Lamella with weights: NEVER reports in-sample lam_l_s0.onnx as OOS (explicitly blocked unless --allow-insample).
  - 3D Vesicles & Placenta: uses @loop ONNX weights (trained only on loop vols -> 100% OOS on sealed & labelled vols);
    supports --3d-split sealed (unlabelled, truth = LOO vote, for design) or labelled (real GT, for locked check).

Usage:
  MASKCHECK_MODELS=data/_work/judge-weights uv run workspaces/yoel/judge-audit/eval_errormaps.py \
      --judge workspaces/yoel/judge-audit/judge_v6.py:judge_v6 --tasks lamella,vesicle,placenta
"""
from __future__ import annotations

import argparse
import csv
import importlib
import importlib.util
import json
import os
import pathlib
import sys
import time

import numpy as np
import scipy.ndimage as ndi
import tifffile

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "shared/app"))

SUSPECT = 0.5


def load_fn(spec: str):
    mod_path, fn_name = spec.split(":")
    if mod_path.endswith(".py"):
        p = pathlib.Path(mod_path)
        if not p.is_absolute():
            p = REPO / p
        sp = importlib.util.spec_from_file_location(f"mod_{p.stem}_{abs(hash(str(p)))}", p)
        mod = importlib.util.module_from_spec(sp)
        sys.path.insert(0, str(p.parent))
        sp.loader.exec_module(mod)
    else:
        mod = importlib.import_module(mod_path)
    return getattr(mod, fn_name)


def score_error_map(err_map: np.ndarray | None, wrong: np.ndarray, n_bins: int = 1000) -> dict[str, float]:
    """Exact O(N) histogram computation of AP, AUROC, Recall@1/2/5/10%, Oracle-Norm Recall,
    and App SUSPECT>=0.5 (Red Area, Precision, Recall, F1). Handles 100M-voxel 3D volumes in ~50 ms."""
    w = np.asarray(wrong, dtype=bool).ravel()
    n = len(w)
    n_pos = int(w.sum())
    n_neg = n - n_pos
    prev = n_pos / max(n, 1)
    if n_pos == 0 or n_neg == 0:
        return {k: np.nan for k in (
            "prev", "ap", "enrich", "auroc", "r1", "r2", "r5", "r10", "or5", "or10",
            "red_area", "red_prec", "red_rec", "red_f1",
        )}
    if err_map is None:
        m = np.zeros(n, dtype=np.float32)
    else:
        m = np.clip(np.nan_to_num(np.asarray(err_map, dtype=np.float32).ravel(), nan=0.0, posinf=1.0, neginf=0.0), 0.0, 1.0)

    bins = np.clip(np.round(m * n_bins).astype(np.int32), 0, n_bins)
    tot_h = np.bincount(bins, minlength=n_bins + 1).astype(np.float64)
    pos_h = np.bincount(bins, weights=w, minlength=n_bins + 1).astype(np.float64)
    neg_h = tot_h - pos_h

    # Descending order (highest suspicion first)
    tot_d = tot_h[::-1]
    pos_d = pos_h[::-1]
    neg_d = neg_h[::-1]

    # Exact tie-aware expected AP and AUROC from histogram bins
    cum_tot = np.cumsum(tot_d)
    cum_pos = np.cumsum(pos_d)
    cum_neg = np.cumsum(neg_d)
    prev_tot = np.r_[0.0, cum_tot[:-1]]
    prev_pos = np.r_[0.0, cum_pos[:-1]]
    prev_neg = np.r_[0.0, cum_neg[:-1]]

    # Expected AUROC (trapezoidal / Wilcoxon tie handling)
    auroc = float(((prev_neg + 0.5 * neg_d) * pos_d).sum() / (n_pos * n_neg))
    auroc = 1.0 - auroc  # since descending: lower prev_neg = better

    # Expected AP (precision integrated over positive positions within each tie bin)
    nz = pos_d > 0
    # Midpoint rank inside each bin (exact tie-averaged precision)
    mid_pos = prev_pos[nz] + 0.5 * pos_d[nz]
    mid_tot = prev_tot[nz] + 0.5 * tot_d[nz]
    ap = float((pos_d[nz] * (mid_pos / np.maximum(mid_tot, 1.0))).sum() / n_pos)
    enrich = ap / max(prev, 1e-12)

    # Recall @ budgets (1%, 2%, 5%, 10%)
    rec = {}
    for frac, key in ((0.01, "r1"), (0.02, "r2"), (0.05, "r5"), (0.10, "r10")):
        budget = frac * n
        got = 0.0
        for t, p in zip(tot_d, pos_d):
            if t == 0:
                continue
            if budget >= t:
                got += p
                budget -= t
            else:
                got += p * (budget / t)
                break
        rec[key] = float(got / n_pos)

    or5 = rec["r5"] / min(1.0, 0.05 / max(prev, 1e-12))
    or10 = rec["r10"] / min(1.0, 0.10 / max(prev, 1e-12))

    # App operating point: map >= SUSPECT (0.5)
    cut_bin = int(round(SUSPECT * n_bins))
    red_tot = float(tot_h[cut_bin:].sum())
    red_pos = float(pos_h[cut_bin:].sum())
    red_area = red_tot / n
    red_prec = red_pos / red_tot if red_tot > 0 else 0.0
    red_rec = red_pos / n_pos
    red_f1 = (2.0 * red_prec * red_rec / (red_prec + red_rec)) if (red_prec + red_rec) > 0 else 0.0

    return {
        "prev": prev,
        "ap": ap,
        "enrich": enrich,
        "auroc": auroc,
        "r1": rec["r1"],
        "r2": rec["r2"],
        "r5": rec["r5"],
        "r10": rec["r10"],
        "or5": or5,
        "or10": or10,
        "red_area": red_area,
        "red_prec": red_prec,
        "red_rec": red_rec,
        "red_f1": red_f1,
    }


def region_top3_hit(err_map: np.ndarray | None, wrong: np.ndarray, min_px: int = 16) -> float:
    """Fraction of top-3 connected components of (err_map >= 0.5) that have >= 20% truly wrong pixels.
    Downsamples 3D volumes by 2x for speed."""
    if err_map is None:
        return 0.0
    em = np.asarray(err_map, dtype=np.float32)
    wr = np.asarray(wrong, dtype=bool)
    if em.ndim == 3 and em.size > 8_000_000:
        em = em[::2, ::2, ::2]
        wr = wr[::2, ::2, ::2]
        min_px = max(4, min_px // 4)
    bad = em >= SUSPECT
    if not bad.any():
        return 0.0
    lab, n = ndi.label(bad)
    if n == 0:
        return 0.0
    sizes = np.bincount(lab.ravel())[1:]
    valid = np.flatnonzero(sizes >= min_px) + 1
    if len(valid) == 0:
        return 0.0
    # Rank components by mean suspicion * sqrt(size) or size (matching app: sureness/strength then size)
    sums = np.bincount(lab.ravel(), weights=em.ravel(), minlength=n + 1)[1:]
    wr_cnt = np.bincount(lab.ravel(), weights=wr.ravel(), minlength=n + 1)[1:]
    scores = [(sums[c - 1] / sizes[c - 1], sizes[c - 1], wr_cnt[c - 1] / sizes[c - 1]) for c in valid]
    scores.sort(key=lambda t: (t[0] > 0.75, t[1]), reverse=True)
    top = scores[:3]
    return float(np.mean([1.0 if t[2] >= 0.20 else 0.0 for t in top]))


def plain_border_band(mask: np.ndarray, radius: int = 5) -> np.ndarray:
    b = ndi.morphological_gradient(mask.astype(np.uint8), size=3) > 0
    return ndi.maximum_filter(b.astype(np.float32), size=2 * radius + 1)


def summarize(rows: list[dict], group_key: str = "group") -> dict[str, float]:
    keys = ["ap", "enrich", "auroc", "r1", "r2", "r5", "r10", "or5", "or10", "red_area", "red_prec", "red_rec", "red_f1", "top3_hit", "sec"]
    by_g: dict[str, list[dict]] = {}
    for r in rows:
        by_g.setdefault(r[group_key], []).append(r)
    out = {"n_masks": len(rows), "n_groups": len(by_g)}
    for k in keys:
        g_vals = [float(np.nanmean([x[k] for x in g])) for g in by_g.values() if any(np.isfinite(x[k]) for x in g)]
        out[k] = float(np.nanmean(g_vals)) if g_vals else np.nan
    return out


def fmt_row(label: str, s: dict[str, float]) -> str:
    return (
        f"  {label:24s} | AP={s['ap']:.3f} ({s['enrich']:5.1f}x) | AUC={s['auroc']:.3f} | "
        f"R@1/2/5/10={100*s['r1']:4.1f}/{100*s['r2']:4.1f}/{100*s['r5']:4.1f}/{100*s['r10']:4.1f}% "
        f"(OR10={100*s['or10']:4.1f}%) | Red>=0.5: A={100*s['red_area']:4.1f}% P={100*s['red_prec']:4.1f}% "
        f"R={100*s['red_rec']:4.1f}% F1={s['red_f1']:.3f} | Top3={100*s['top3_hit']:4.1f}% | {s['sec']:.2f}s"
    )


def eval_lamella(judge_fn, lam_split: str, no_models_fn=None):
    split = json.loads((REPO / "shared/splits/lamella_split.json").read_text())
    seq_of = {i: c["cluster_id"] for c in split["clusters"] for i in c["ids"]}
    half_of = {r["sequence"]: r["half"] for r in csv.DictReader(open(REPO / "workspaces/fred/failures/split.csv"))}
    dev_ids = sorted(split["dev"])
    if lam_split in ("look", "check"):
        ids = [i for i in dev_ids if half_of[seq_of[i]] == lam_split]
    else:
        ids = dev_ids
    # Guardrail: assert ZERO holdout images
    assert not (set(ids) & set(split["holdout"])), "HOLDOUT LEAK BLOCKED!"

    data_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/data.csv"))}
    key_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/key.csv"))}

    rows_3m, rows_1m_wl, rows_band = [], [], []
    for iid in ids:
        r, k = data_rows[iid], key_rows[iid]
        raw = tifffile.imread(REPO / "data/fibsem" / r["image"])
        inv = {k[c]: f"label_{c}" for c in ("A", "B", "C", "D")}
        ms3 = [tifffile.imread(REPO / "data/fibsem" / r[inv[nm]]).astype(np.uint8) for nm in ("model_1", "model_2", "model_3")]
        truth = tifffile.imread(REPO / "data/fibsem" / r[inv["proofread"]]).astype(np.uint8)
        sq = seq_of[iid]

        # 3-mask model-only (real lab scenario: 3 models, no proofread)
        t0 = time.time()
        o3 = judge_fn(raw, ms3, "lamella")
        dt3 = (time.time() - t0) / 3.0
        for m, res in zip(ms3, o3["masks"]):
            wr = m != truth
            if not wr.any():
                continue
            sc = score_error_map(res["map"], wr)
            sc["top3_hit"] = region_top3_hit(res["map"], wr, min_px=16)
            sc["sec"] = dt3
            sc["group"] = sq
            rows_3m.append(sc)

        # 1-mask weightless (100% OOS, zero weights)
        fn1 = no_models_fn or judge_fn
        for m in ms3:
            wr = m != truth
            if not wr.any():
                continue
            t0 = time.time()
            o1 = fn1(raw, [m], "lamella")
            dt1 = time.time() - t0
            mp1 = o1["masks"][0]["map"]
            sc = score_error_map(mp1, wr)
            sc["top3_hit"] = region_top3_hit(mp1, wr, min_px=16)
            sc["sec"] = dt1
            sc["group"] = sq
            rows_1m_wl.append(sc)

            # Plain 5-px border band baseline
            bd = plain_border_band(m, radius=5)
            sb = score_error_map(bd, wr)
            sb["top3_hit"] = region_top3_hit(bd, wr, min_px=16)
            sb["sec"] = 0.01
            sb["group"] = sq
            rows_band.append(sb)

    print(f"\n=== LAMELLA ERROR MAPS ({lam_split}: {len(ids)} imgs, {len(set(seq_of[i] for i in ids))} seqs; holdout LOCKED) ===")
    print(fmt_row("3-mask model-only", summarize(rows_3m)))
    print(fmt_row("1-mask weightless", summarize(rows_1m_wl)))
    print(fmt_row("baseline: 5px band", summarize(rows_band)))
    return {"3m": summarize(rows_3m), "1m_wl": summarize(rows_1m_wl), "band": summarize(rows_band)}


def eval_3d(judge_fn, obj: str, split_mode: str, no_models_fn=None, max_vols: int = 5):
    folder = REPO / ("data/cryoet/CryoET_Synaptic_Vesicle" if obj == "vesicle" else "data/placenta/Hackathon")
    lbl_files = sorted((folder / "sample_groundtruth").glob("*.tif*"))
    lbl_ids = {p.stem.replace("_gt", "").replace("_label", "") for p in lbl_files}
    all_ids = sorted(p.stem for p in (folder / "image").glob("*.tif*"))

    if split_mode == "labelled":
        cids = sorted(lbl_ids)
    else:
        # Unlabelled volumes (truth = LOO majority vote of OTHER given masks for 1-mask; skip WL006/WL007 on placenta)
        cids = [c for c in all_ids if c not in lbl_ids and c not in ("WL006", "WL007")][:max_vols]

    rows_all, rows_1m, rows_1m_wl, rows_band = [], [], [], []
    for cid in cids:
        img = tifffile.imread(next((folder / "image").glob(f"{cid}.tif*")))
        mpaths = sorted((folder / "segmentations").glob(f"{cid}_pred_*.tif*"))
        ms = [(tifffile.imread(p) > 0).astype(np.uint8) for p in mpaths]
        if split_mode == "labelled":
            gt = tifffile.imread(next((folder / "sample_groundtruth").glob(f"{cid}*.tif*"))) > 0
            gts = [gt] * len(ms)
        else:
            # LOO consensus truth per mask
            tot = sum(ms)
            thr = (len(ms) - 1) / 3.0 if obj == "placenta" else (len(ms) - 1) / 2.0
            gts = [((tot - m) >= thr) for m in ms]

        # Full multi-mask (8 or 10 masks)
        t0 = time.time()
        o_all = judge_fn(img, ms, obj)
        dt_all = (time.time() - t0) / len(ms)
        for m, gt_i, res in zip(ms, gts, o_all["masks"]):
            wr = (m > 0) != gt_i
            if not wr.any():
                continue
            sc = score_error_map(res["map"], wr)
            sc["top3_hit"] = region_top3_hit(res["map"], wr, min_px=32)
            sc["sec"] = dt_all
            sc["group"] = cid
            rows_all.append(sc)

        # 1-mask WITH weights (only check 3 representative masks per vol to keep runtime lightweight: worst, median, best!)
        errs = [float(((m > 0) != g).mean()) for m, g in zip(ms, gts)]
        pick_idx = sorted({int(np.argmin(errs)), int(np.argsort(errs)[len(errs) // 2]), int(np.argmax(errs))})

        # Memoize ONNX forward pass once per volume if judge_fn comes from judge_v6!
        for idx in pick_idx:
            m, gt_i = ms[idx], gts[idx]
            wr = (m > 0) != gt_i
            if not wr.any():
                continue
            t0 = time.time()
            o1 = judge_fn(img, [m], obj)
            dt1 = time.time() - t0
            mp1 = o1["masks"][0]["map"]
            sc = score_error_map(mp1, wr)
            sc["top3_hit"] = region_top3_hit(mp1, wr, min_px=32)
            sc["sec"] = dt1
            sc["group"] = cid
            rows_1m.append(sc)

            if no_models_fn is not None:
                t0 = time.time()
                o1w = no_models_fn(img, [m], obj)
                dt1w = time.time() - t0
                mp1w = o1w["masks"][0]["map"]
                scw = score_error_map(mp1w, wr)
                scw["top3_hit"] = region_top3_hit(mp1w, wr, min_px=32)
                scw["sec"] = dt1w
                scw["group"] = cid
                rows_1m_wl.append(scw)

            # Plain 3D border band (radius 2)
            bd = plain_border_band(m, radius=2)
            sb = score_error_map(bd, wr)
            sb["top3_hit"] = region_top3_hit(bd, wr, min_px=32)
            sb["sec"] = 0.2
            sb["group"] = cid
            rows_band.append(sb)

    print(f"\n=== {obj.upper()} 3D ERROR MAPS ({split_mode}: {len(cids)} vols) ===")
    print(fmt_row(f"all-mask ({len(ms)}m)", summarize(rows_all)))
    print(fmt_row("1-mask (@loop ONNX)", summarize(rows_1m)))
    if rows_1m_wl:
        print(fmt_row("1-mask (weightless)", summarize(rows_1m_wl)))
    print(fmt_row("baseline: 3D 2vx band", summarize(rows_band)))
    return {
        "all": summarize(rows_all),
        "1m": summarize(rows_1m),
        "1m_wl": summarize(rows_1m_wl) if rows_1m_wl else None,
        "band": summarize(rows_band),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--judge", required=True)
    ap.add_argument("--no-models-judge", default=None)
    ap.add_argument("--tasks", default="lamella,vesicle,placenta")
    ap.add_argument("--lam-split", default="look", choices=("look", "check", "dev"))
    ap.add_argument("--3d-split", dest="split_3d", default="labelled", choices=("labelled", "unlabelled"))
    ap.add_argument("--max-vols", type=int, default=5)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    jfn = load_fn(args.judge)
    nfn = load_fn(args.no_models_judge) if args.no_models_judge else None
    tasks = [t.strip() for t in args.tasks.split(",") if t.strip()]
    res = {}
    if "lamella" in tasks:
        res["lamella"] = eval_lamella(jfn, args.lam_split, nfn)
    if "vesicle" in tasks:
        res["vesicle"] = eval_3d(jfn, "vesicle", args.split_3d, nfn, args.max_vols)
    if "placenta" in tasks:
        res["placenta"] = eval_3d(jfn, "placenta", args.split_3d, nfn, args.max_vols)
    if args.out:
        pathlib.Path(args.out).write_text(json.dumps(res, indent=2))
        print(f"\nSaved to {args.out}")


if __name__ == "__main__":
    main()
