# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "scikit-learn", "scikit-image", "tifffile", "imagecodecs", "onnxruntime"]
# ///
"""Comprehensive, leakage-free evaluation suite for any Challenge 1.8 judge.

Usage:
  MASKCHECK_MODELS=data/_work/judge-weights uv run workspaces/yoel/judge-audit/eval_suite.py \
      --judge shared.app.mask_inbox.judge:built_in_judge --tasks torture,lamella,vesicle,placenta

Strict guardrails:
  - Lamella: ONLY loads the 132 `dev` images from shared/splits/lamella_split.json (42 sequences).
    NEVER touches the 37 locked `holdout` images.
  - Candidate order is deterministically shuffled per case before passing to the judge.
  - Reports both per-image and per-sequence metrics (with 95% sequence-bootstrap CI) and 8-bit vs 16-bit splits.
"""
from __future__ import annotations

import argparse
import csv
import glob
import importlib
import importlib.util
import json
import os
import pathlib
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import scipy.ndimage as ndi
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
import tifffile

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "shared/app"))
sys.path.insert(0, str(REPO / "shared/interface"))

import judgement as J  # noqa: E402


def load_judge(spec: str):
    mod_path, fn_name = spec.split(":")
    if mod_path.endswith(".py"):
        p = pathlib.Path(mod_path)
        if not p.is_absolute():
            p = REPO / p
        sp = importlib.util.spec_from_file_location("custom_judge_mod", p)
        mod = importlib.util.module_from_spec(sp)
        sys.path.insert(0, str(p.parent))
        sp.loader.exec_module(mod)
    else:
        mod = importlib.import_module(mod_path)
    return getattr(mod, fn_name)


def dice_bin(a: np.ndarray, b: np.ndarray) -> float:
    a = a > 0
    b = b > 0
    s = int(a.sum()) + int(b.sum())
    return float(2 * int((a & b).sum()) / s) if s else 1.0


def surface_dice_bin(a: np.ndarray, b: np.ndarray, tol: int = 1) -> float:
    a = a > 0
    b = b > 0
    if a.size > 20_000_000:
        a = a[::2, ::2, ::2]
        b = b[::2, ::2, ::2]
    ba = a ^ ndi.binary_erosion(a)
    bb = b ^ ndi.binary_erosion(b)
    sa, sb = int(ba.sum()), int(bb.sum())
    if sa + sb == 0:
        return 1.0
    if sa == 0 or sb == 0:
        return 0.0
    da = ndi.distance_transform_edt(~bb)
    db = ndi.distance_transform_edt(~ba)
    na = int((da[ba] <= tol).sum())
    nb = int((db[bb] <= tol).sum())
    return float((na + nb) / (sa + sb))


def error_map_recalls(err_map: np.ndarray | None, wrong: np.ndarray, fracs=(0.05, 0.10, 0.20)) -> dict[float, float]:
    """Exact expected fraction of truly wrong pixels/voxels captured in the top-f highest-scoring pixels (O(N), no giant argsort!)."""
    n_wrong = int(wrong.sum())
    if n_wrong == 0:
        return {f: np.nan for f in fracs}
    if err_map is None:
        return {f: 0.0 for f in fracs}
    m = np.asarray(err_map, dtype=np.float32).ravel()
    w = np.asarray(wrong, dtype=bool).ravel()
    n = len(m)
    bins = np.clip((np.nan_to_num(m, nan=0.0) * 1000.0).astype(np.int32), 0, 1000)
    tot_h = np.bincount(bins, minlength=1001).astype(np.float64)
    wrg_h = np.bincount(bins, weights=w, minlength=1001).astype(np.float64)
    out = {}
    for f in fracs:
        budget = f * n
        got_w = 0.0
        for b in range(1000, -1, -1):
            cnt = tot_h[b]
            if cnt == 0:
                continue
            if budget >= cnt:
                got_w += wrg_h[b]
                budget -= cnt
            else:
                got_w += wrg_h[b] * (budget / cnt)
                break
        out[f] = float(got_w / n_wrong)
    return out


def safe_spearman(x, y) -> float:
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 2 or np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return 0.0
    r = float(spearmanr(x, y).statistic)
    return 0.0 if np.isnan(r) else r


def seq_bootstrap_ci(vals_by_seq: dict[str, list[float]], n_boot: int = 2000, seed: int = 0) -> tuple[float, float, float]:
    seqs = sorted(vals_by_seq.keys())
    seq_means = np.array([float(np.mean(vals_by_seq[s])) for s in seqs])
    mean = float(seq_means.mean())
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(seq_means), size=(n_boot, len(seq_means)))
    boots = seq_means[idx].mean(axis=1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return mean, float(lo), float(hi)


# ---------------- A. INTERFACE & TORTURE TESTS ----------------

def run_torture_tests(judge_fn) -> dict:
    print("\n=== A. INTERFACE, DETERMINISM & TORTURE TESTS ===")
    rng = np.random.default_rng(42)
    results = {"passed": [], "failed": []}

    def check_case(name, img, masks, obj):
        try:
            out = judge_fn(img, masks, obj)
            J.check(out, masks)
            results["passed"].append(name)
            return out
        except Exception as e:
            results["failed"].append(f"{name}: {type(e).__name__}: {e}")
            return None

    # Synthetic 2D lamella (odd shape)
    im2 = rng.uniform(50, 200, (129, 163)).astype(np.uint8)
    m_base = np.zeros((129, 163), np.uint8)
    m_base[30:95, 40:120] = 2
    m_base[24:30, 40:120] = 1
    m_base[35:90, 10:35] = 4
    im2[m_base == 1] = 230
    im2[m_base == 2] = 140
    im2[m_base == 4] = 20
    m2 = m_base.copy(); m2[40:60, 115:125] = 0
    m3 = m_base.copy(); m3[85:95, 40:80] = 4
    m4 = m_base.copy(); m4[10:15, 10:15] = 2  # loose lamella piece

    for n, ms in [(1, [m_base]), (2, [m_base, m2]), (3, [m_base, m2, m3]), (4, [m_base, m2, m3, m4])]:
        check_case(f"lamella_{n}m_odd", im2, ms, "lamella")

    # 16-bit lamella
    check_case("lamella_16bit", (im2.astype(np.uint16) * 200), [m_base, m2, m3, m4], "lamella")
    # RGB lamella
    check_case("lamella_rgb", np.stack([im2] * 3, -1), [m_base, m2, m3], "lamella")
    # Edge cases: empty mask, constant image, duplicate masks
    check_case("lamella_empty_mask_1", im2, [np.zeros_like(m_base)], "lamella")
    check_case("lamella_empty_mask_3", im2, [np.zeros_like(m_base), m_base, m2], "lamella")
    check_case("lamella_const_img", np.full_like(im2, 42), [m_base, m2, m3], "lamella")
    check_case("lamella_duplicates", im2, [m_base, m_base.copy(), m_base.copy()], "lamella")

    # Determinism check (4-mask lamella)
    o1 = check_case("lamella_det_1", im2, [m_base, m2, m3, m4], "lamella")
    o2 = check_case("lamella_det_2", im2, [m_base, m2, m3, m4], "lamella")
    if o1 and o2:
        diff_rank = max(abs(a["rank_score"] - b["rank_score"]) for a, b in zip(o1["masks"], o2["masks"]))
        if diff_rank > 1e-6 or o1["verdict"] != o2["verdict"]:
            results["failed"].append(f"lamella_determinism: rank diff {diff_rank:.2e}, verdicts {o1['verdict']} vs {o2['verdict']}")
        else:
            results["passed"].append("lamella_determinism")

    # Permutation invariance check (4-mask lamella)
    perm = [2, 0, 3, 1]
    ms_list = [m_base, m2, m3, m4]
    op = check_case("lamella_perm", im2, [ms_list[i] for i in perm], "lamella")
    if o1 and op:
        max_d = max(abs(o1["masks"][orig]["rank_score"] - op["masks"][pos]["rank_score"]) for pos, orig in enumerate(perm))
        max_q = max(abs((o1["masks"][orig]["quality"] or 0) - (op["masks"][pos]["quality"] or 0)) for pos, orig in enumerate(perm))
        if max_d > 1e-5 or max_q > 1e-5 or o1["verdict"] != op["verdict"]:
            results["failed"].append(f"lamella_perm_invariance: rank_diff={max_d:.4f}, qual_diff={max_q:.4f}, verdict={o1['verdict']} vs {op['verdict']}")
        else:
            results["passed"].append("lamella_perm_invariance")

    # Synthetic 3D (odd shape)
    im3 = rng.uniform(0, 255, (19, 65, 67)).astype(np.float32)
    v1 = np.zeros((19, 65, 67), np.uint8); v1[4:15, 20:45, 20:45] = 1
    v2 = np.zeros((19, 65, 67), np.uint8); v2[4:15, 22:45, 20:45] = 1
    v3 = np.zeros((19, 65, 67), np.uint8); v3[4:14, 20:42, 22:45] = 1
    for obj in ("vesicle", "placenta"):
        check_case(f"{obj}_1m", im3, [v1], obj)
        check_case(f"{obj}_2m", im3, [v1, v2], obj)
        o3a = check_case(f"{obj}_3m", im3, [v1, v2, v3], obj)
        o3b = check_case(f"{obj}_3m_perm", im3, [v3, v1, v2], obj)
        if o3a and o3b:
            p3 = [2, 0, 1]
            md = max(abs(o3a["masks"][orig]["rank_score"] - o3b["masks"][pos]["rank_score"]) for pos, orig in enumerate(p3))
            if md > 1e-5 or o3a["verdict"] != o3b["verdict"]:
                results["failed"].append(f"{obj}_perm_invariance: rank_diff={md:.4f}")
            else:
                results["passed"].append(f"{obj}_perm_invariance")
        check_case(f"{obj}_empty_1m", im3, [np.zeros_like(v1)], obj)

    print(f"  Passed: {len(results['passed'])}, Failed: {len(results['failed'])}")
    for f in results["failed"]:
        print(f"    FAIL: {f}")
    return results


# ---------------- B. LAMELLA DEV EVAL (132 DEV IMAGES ONLY) ----------------

def _eval_one_lamella(args):
    judge_spec, row, key_row, cluster, bit_depth, eval_1_2 = args
    judge_fn = load_judge(judge_spec)
    root = REPO / "data/fibsem"
    img = tifffile.imread(root / row["image"])
    slots = ["A", "B", "C", "D"]
    raw_masks = [tifffile.imread(root / row[f"label_{s}"]) for s in slots]
    raw_roles = [key_row[s] for s in slots]

    # Deterministic shuffle of the 4 slots
    img_id = row["image_id"]
    seed = int(img_id.split("_")[1]) * 7919 + 13
    perm = np.random.default_rng(seed).permutation(4)
    masks4 = [raw_masks[i] for i in perm]
    roles4 = [raw_roles[i] for i in perm]
    p_idx = roles4.index("proofread")
    truth = masks4[p_idx]
    accs4 = [float((m == truth).mean()) for m in masks4]

    # 1. 4-mask eval
    t0 = time.perf_counter()
    out4 = judge_fn(img, masks4, "lamella")
    t4 = time.perf_counter() - t0
    ranks4 = [m["rank_score"] for m in out4["masks"]]
    top4 = int(np.argmax(ranks4))
    p_first = int(top4 == p_idx)
    sp4 = safe_spearman(ranks4, accs4)

    # Error map recalls on the 3 model masks in 4-mask mode
    m_idxs = [i for i in range(4) if i != p_idx]
    map_rec4 = {0.05: [], 0.10: [], 0.20: []}
    for i in m_idxs:
        rec = error_map_recalls(out4["masks"][i]["map"], masks4[i] != truth)
        for k, v in rec.items():
            if not np.isnan(v):
                map_rec4[k].append(v)

    # 2. 3-mask eval (model masks only, shuffled)
    masks3 = [masks4[i] for i in m_idxs]
    accs3 = [accs4[i] for i in m_idxs]
    out3 = judge_fn(img, masks3, "lamella")
    ranks3 = [m["rank_score"] for m in out3["masks"]]
    quals3 = [m["quality"] for m in out3["masks"]]
    top3 = int(np.argmax(ranks3))
    lost3 = float(max(accs3) - accs3[top3])
    sp3 = safe_spearman(ranks3, accs3)
    verdict3 = out3["verdict"]
    top3_acc = accs3[top3]

    # 3. 1-mask and 2-mask eval
    one_scores = []
    map_rec1 = {0.05: [], 0.10: [], 0.20: []}
    pair_mm = []
    pair_pm = []
    if eval_1_2:
        for i in range(3):
            o1 = judge_fn(img, [masks3[i]], "lamella")
            one_scores.append(float(o1["masks"][0]["rank_score"]))
            rec = error_map_recalls(o1["masks"][0]["map"], masks3[i] != truth)
            for k, v in rec.items():
                if not np.isnan(v):
                    map_rec1[k].append(v)
        # 2-mask pairs among the 3 models
        for a in range(3):
            for b in range(a + 1, 3):
                if abs(accs3[a] - accs3[b]) < 1e-9:
                    continue
                o2 = judge_fn(img, [masks3[a], masks3[b]], "lamella")
                r2 = [m["rank_score"] for m in o2["masks"]]
                pred_a = r2[0] > r2[1]
                true_a = accs3[a] > accs3[b]
                pair_mm.append(int(pred_a == true_a) if r2[0] != r2[1] else 0.5)
        # 2-mask pairs: proofread vs each model
        for i in range(3):
            # Alternate order deterministically
            if (seed + i) % 2 == 0:
                o2 = judge_fn(img, [truth, masks3[i]], "lamella")
                r2 = [m["rank_score"] for m in o2["masks"]]
                pair_pm.append(1.0 if r2[0] > r2[1] else (0.5 if r2[0] == r2[1] else 0.0))
            else:
                o2 = judge_fn(img, [masks3[i], truth], "lamella")
                r2 = [m["rank_score"] for m in o2["masks"]]
                pair_pm.append(1.0 if r2[1] > r2[0] else (0.5 if r2[0] == r2[1] else 0.0))

    return dict(
        image_id=img_id, cluster=cluster, bit_depth=bit_depth, t4=t4,
        p_first=p_first, sp4=sp4, p_quality=out4["masks"][p_idx]["quality"],
        verdict4=out4["verdict"],
        map_rec4={k: float(np.mean(v)) if v else np.nan for k, v in map_rec4.items()},
        lost3=lost3, sp3=sp3, top3_acc=top3_acc, verdict3=verdict3,
        accs3=accs3, ranks3=ranks3, quals3=quals3,
        one_scores=one_scores,
        map_rec1={k: float(np.mean(v)) if v else np.nan for k, v in map_rec1.items()},
        pair_mm=pair_mm, pair_pm=pair_pm,
    )


def run_lamella_eval(judge_spec: str, workers: int = 6, eval_1_2: bool = True) -> dict:
    print("\n=== B. LAMELLA DEV EVAL (132 dev images, 42 sequences, holdout LOCKED) ===")
    split = json.loads((REPO / "shared/splits/lamella_split.json").read_text())
    dev_ids = set(split["dev"])
    assert len(dev_ids) == 132
    cluster_of = {iid: c["cluster_id"] for c in split["clusters"] for iid in c["ids"]}
    bits_of = {iid: c["bits"] for c in split["clusters"] for iid in c["ids"]}

    data_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/data.csv"))}
    key_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/key.csv"))}

    tasks = [
        (judge_spec, data_rows[iid], key_rows[iid], cluster_of[iid], bits_of[iid], eval_1_2)
        for iid in sorted(dev_ids)
    ]

    t0 = time.perf_counter()
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            rows = list(ex.map(_eval_one_lamella, tasks))
    else:
        rows = [_eval_one_lamella(t) for t in tasks]
    elapsed = time.perf_counter() - t0

    # Aggregate 4-mask
    by_seq_top1 = {}
    by_seq_top1_8 = {}
    by_seq_top1_16 = {}
    by_seq_sp4 = {}
    for r in rows:
        c = r["cluster"]
        by_seq_top1.setdefault(c, []).append(r["p_first"])
        by_seq_sp4.setdefault(c, []).append(r["sp4"])
        if r["bit_depth"] == 8:
            by_seq_top1_8.setdefault(c, []).append(r["p_first"])
        else:
            by_seq_top1_16.setdefault(c, []).append(r["p_first"])

    img_top1 = float(np.mean([r["p_first"] for r in rows]))
    seq_top1, lo, hi = seq_bootstrap_ci(by_seq_top1)
    seq_top1_8, lo8, hi8 = seq_bootstrap_ci(by_seq_top1_8)
    seq_top1_16, lo16, hi16 = seq_bootstrap_ci(by_seq_top1_16)
    img_top1_8 = float(np.mean([r["p_first"] for r in rows if r["bit_depth"] == 8]))
    img_top1_16 = float(np.mean([r["p_first"] for r in rows if r["bit_depth"] == 16]))
    img_sp4 = float(np.mean([r["sp4"] for r in rows]))
    seq_sp4, s_lo, s_hi = seq_bootstrap_ci(by_seq_sp4)

    rec4 = {f: float(np.nanmean([r["map_rec4"][f] for r in rows])) for f in (0.05, 0.10, 0.20)}

    # Aggregate 3-mask
    all_accs3 = np.concatenate([r["accs3"] for r in rows])
    all_quals3 = np.concatenate([[q if q is not None else np.nan for q in r["quals3"]] for r in rows])
    all_ranks3 = np.concatenate([r["ranks3"] for r in rows])
    bad_cut = float(np.quantile(all_accs3, 0.25))
    fine3 = (all_accs3 >= bad_cut).astype(int)
    spot3_qual = float(roc_auc_score(fine3, all_quals3)) if not np.isnan(all_quals3).any() else np.nan
    spot3_rank = float(roc_auc_score(fine3, all_ranks3))

    by_seq_lost3 = {}
    by_seq_sp3 = {}
    for r in rows:
        by_seq_lost3.setdefault(r["cluster"], []).append(r["lost3"])
        by_seq_sp3.setdefault(r["cluster"], []).append(r["sp3"])
    seq_lost3 = float(np.mean([np.mean(v) for v in by_seq_lost3.values()]))
    seq_sp3 = float(np.mean([np.mean(v) for v in by_seq_sp3.values()]))

    verdict_stats = {}
    for mode in ("cautious", "balanced", "lenient"):
        acc_rows = [r for r in rows if r["verdict3"][mode] == "accept"]
        rej_rows = [r for r in rows if r["verdict3"][mode] == "reject"]
        bad_acc = sum(1 for r in acc_rows if r["top3_acc"] < bad_cut)
        bad_rej = sum(1 for r in rej_rows if r["top3_acc"] < bad_cut)
        verdict_stats[mode] = dict(
            accept_rate=len(acc_rows) / len(rows),
            bad_among_accept=bad_acc / max(len(acc_rows), 1),
            reject_rate=len(rej_rows) / len(rows),
            bad_among_reject=bad_rej / max(len(rej_rows), 1),
        )

    # 1-mask and 2-mask
    spot1 = np.nan
    rec1 = {0.05: np.nan, 0.10: np.nan, 0.20: np.nan}
    pair_mm_acc = np.nan
    pair_pm_acc = np.nan
    if eval_1_2:
        all_one = np.concatenate([r["one_scores"] for r in rows])
        spot1 = float(roc_auc_score(fine3, all_one))
        rec1 = {f: float(np.nanmean([r["map_rec1"][f] for r in rows])) for f in (0.05, 0.10, 0.20)}
        pair_mm_acc = float(np.mean([v for r in rows for v in r["pair_mm"]]))
        pair_pm_acc = float(np.mean([v for r in rows for v in r["pair_pm"]]))

    print(f"  Done 132 dev images in {elapsed:.1f}s (mean 4-mask latency: {np.mean([r['t4'] for r in rows]):.3f}s)")
    print(f"  [4-mask] Proofread Top-1:  {100*img_top1:.1f}% img | {100*seq_top1:.1f}% seq (95% CI {100*lo:.1f}-{100*hi:.1f}%)")
    print(f"           8-bit (113/36):   {100*img_top1_8:.1f}% img | {100*seq_top1_8:.1f}% seq ({100*lo8:.1f}-{100*hi8:.1f}%)")
    print(f"           16-bit (19/6):    {100*img_top1_16:.1f}% img | {100*seq_top1_16:.1f}% seq ({100*lo16:.1f}-{100*hi16:.1f}%)")
    print(f"  [4-mask] Full Order Spear: {img_sp4:.3f} img | {seq_sp4:.3f} seq ({s_lo:.3f}-{s_hi:.3f})")
    print(f"  [4-mask] Error Map Rec:    @5%={100*rec4[0.05]:.1f}%  @10%={100*rec4[0.10]:.1f}%  @20%={100*rec4[0.20]:.1f}%")
    print(f"  [3-mask] Model-only:       Lost={100*seq_lost3:.3f}% px | Spear={seq_sp3:.3f} | Spot AUROC(qual)={spot3_qual:.3f} (rank={spot3_rank:.3f})")
    for m, st in verdict_stats.items():
        print(f"           Verdict {m:8s}: Acc={100*st['accept_rate']:4.1f}% (bad={100*st['bad_among_accept']:4.1f}%) | Rej={100*st['reject_rate']:4.1f}% (truly bad={100*st['bad_among_reject']:4.1f}%)")
    if eval_1_2:
        print(f"  [2-mask] Pairwise Acc:     Model-vs-Model={100*pair_mm_acc:.1f}% | Proofread-vs-Model={100*pair_pm_acc:.1f}%")
        print(f"  [1-mask] Spot AUROC:       {spot1:.3f} | Error Map Rec @5%={100*rec1[0.05]:.1f}% @10%={100*rec1[0.10]:.1f}% @20%={100*rec1[0.20]:.1f}%")

    return dict(
        img_top1=img_top1, seq_top1=seq_top1, seq_top1_ci=(lo, hi),
        img_top1_8=img_top1_8, seq_top1_8=seq_top1_8,
        img_top1_16=img_top1_16, seq_top1_16=seq_top1_16,
        img_sp4=img_sp4, seq_sp4=seq_sp4, rec4=rec4,
        seq_lost3=seq_lost3, seq_sp3=seq_sp3, spot3_qual=spot3_qual, spot3_rank=spot3_rank,
        verdict_stats=verdict_stats, spot1=spot1, rec1=rec1,
        pair_mm_acc=pair_mm_acc, pair_pm_acc=pair_pm_acc,
        per_image=rows,
    )


# ---------------- C & D. 3D VESICLES & PLACENTA EVAL ----------------

def run_3d_eval(judge_fn, obj: str, eval_1_2: bool = True, eval_sub3: bool = True, check_wl006: bool = True) -> dict:
    if obj == "vesicle":
        root = REPO / "data/cryoet/CryoET_Synaptic_Vesicle"
        gt_files = sorted(glob.glob(str(root / "sample_groundtruth/*_gt.tif*")))
    else:
        root = REPO / "data/placenta/Hackathon"
        gt_files = sorted(glob.glob(str(root / "sample_groundtruth/*_gt.tif*")))

    print(f"\n=== {'C. 3D VESICLES' if obj == 'vesicle' else 'D. 3D PLACENTA'} EVAL ({len(gt_files)} labelled volumes) ===")
    vol_reports = []
    all_1m_scores, all_1m_dices = [], []
    all_1m_sp, all_2m_acc = [], []
    all_sub3_sp, all_sub3_lost = [], []

    for gtf in gt_files:
        vol_id = os.path.basename(gtf).split("_gt")[0]
        img_path = glob.glob(str(root / f"image/{vol_id}.tif*"))[0]
        seg_paths = sorted(glob.glob(str(root / f"segmentations/{vol_id}_pred_*.tif*")))
        img = tifffile.imread(img_path)
        gt = tifffile.imread(gtf) > 0
        raw_masks = [tifffile.imread(p) > 0 for p in seg_paths]

        # Deterministic shuffle
        seed = sum(ord(c) for c in vol_id) * 997 + 7
        perm = np.random.default_rng(seed).permutation(len(raw_masks))
        masks = [raw_masks[i].astype(np.uint8) for i in perm]
        dices = [dice_bin(m, gt) for m in masks]
        sdices = [surface_dice_bin(m, gt, tol=1) for m in masks]

        t0 = time.perf_counter()
        out = judge_fn(img, masks, obj)
        dt = time.perf_counter() - t0
        ranks = [m["rank_score"] for m in out["masks"]]
        top = int(np.argmax(ranks))
        sp_dice = safe_spearman(ranks, dices)
        sp_sdice = safe_spearman(ranks, sdices)
        lost = float(max(dices) - dices[top])

        # Error map recall across all masks in the volume
        recs = {0.05: [], 0.10: [], 0.20: []}
        for m, res in zip(masks, out["masks"]):
            r = error_map_recalls(res["map"], (m > 0) ^ gt)
            for k, v in r.items():
                if not np.isnan(v):
                    recs[k].append(v)
        rec_mean = {k: float(np.mean(v)) for k, v in recs.items()}

        # Outlier stress test: inject 2 empty/garbage masks
        garbage1 = np.zeros_like(masks[0])
        garbage2 = np.ones_like(masks[0])
        out_stress = judge_fn(img, masks + [garbage1, garbage2], obj)
        ranks_st = [m["rank_score"] for m in out_stress["masks"][:len(masks)]]
        sp_stress = safe_spearman(ranks_st, dices)
        top_st = int(np.argmax([m["rank_score"] for m in out_stress["masks"]]))
        picked_garbage = top_st >= len(masks)

        # 3-mask subsamples
        if eval_sub3:
            rng = np.random.default_rng(seed + 101)
            for _ in range(5):
                idx3 = rng.choice(len(masks), 3, replace=False)
                o3 = judge_fn(img, [masks[i] for i in idx3], obj)
                r3 = [m["rank_score"] for m in o3["masks"]]
                d3 = [dices[i] for i in idx3]
                all_sub3_sp.append(safe_spearman(r3, d3))
                all_sub3_lost.append(float(max(d3) - d3[int(np.argmax(r3))]))

        # 1-mask and 2-mask eval
        rec1_mean = {0.05: np.nan, 0.10: np.nan, 0.20: np.nan}
        sp1 = np.nan
        if eval_1_2:
            s1_vol = []
            r1_vol = {0.05: [], 0.10: [], 0.20: []}
            for m in masks:
                o1 = judge_fn(img, [m], obj)
                s1_vol.append(float(o1["masks"][0]["rank_score"]))
                r = error_map_recalls(o1["masks"][0]["map"], (m > 0) ^ gt)
                for k, v in r.items():
                    if not np.isnan(v):
                        r1_vol[k].append(v)
            sp1 = safe_spearman(s1_vol, dices)
            all_1m_sp.append(sp1)
            all_1m_scores.extend(s1_vol)
            all_1m_dices.extend(dices)
            rec1_mean = {k: float(np.mean(v)) for k, v in r1_vol.items()}
            # Pairwise 2-mask accuracy using 1-mask scores? No, call judge on actual pairs (sample 12 pairs for speed)
            rng2 = np.random.default_rng(seed + 202)
            all_pairs = [(a, b) for a in range(len(masks)) for b in range(a + 1, len(masks)) if abs(dices[a] - dices[b]) > 1e-4]
            chosen_pairs = [all_pairs[i] for i in rng2.choice(len(all_pairs), min(6, len(all_pairs)), replace=False)]
            for a, b in chosen_pairs:
                o2 = judge_fn(img, [masks[a], masks[b]], obj)
                r2 = [m["rank_score"] for m in o2["masks"]]
                all_2m_acc.append(1.0 if (r2[0] > r2[1]) == (dices[a] > dices[b]) else (0.5 if r2[0] == r2[1] else 0.0))

        print(f"  {vol_id}: Spear(Dice)={sp_dice:.3f} | SurfDice={sp_sdice:.3f} | Lost={lost:.4f} | "
              f"Map@10%={100*rec_mean[0.10]:.1f}% | StressSp={sp_stress:.3f} (garb={picked_garbage}) | "
              f"1m-Sp={sp1:.3f} 1m-Map@10%={100*rec1_mean[0.10]:.1f}% | {dt:.1f}s | verdict={out['verdict']['balanced']}", flush=True)

        vol_reports.append(dict(
            vol=vol_id, sp_dice=sp_dice, sp_sdice=sp_sdice, lost=lost,
            rec=rec_mean, sp_stress=sp_stress, picked_garbage=picked_garbage,
            sp1=sp1, rec1=rec1_mean, dt=dt, verdict=out["verdict"],
        ))

    mean_sp = float(np.mean([v["sp_dice"] for v in vol_reports]))
    mean_ssp = float(np.mean([v["sp_sdice"] for v in vol_reports]))
    mean_lost = float(np.mean([v["lost"] for v in vol_reports]))
    mean_rec = {f: float(np.mean([v["rec"][f] for v in vol_reports])) for f in (0.05, 0.10, 0.20)}
    mean_sp1 = float(np.mean(all_1m_sp)) if all_1m_sp else np.nan
    mean_rec1 = {f: float(np.nanmean([v["rec1"][f] for v in vol_reports])) for f in (0.05, 0.10, 0.20)}
    spot1 = float(roc_auc_score((np.array(all_1m_dices) >= np.quantile(all_1m_dices, 0.25)).astype(int), all_1m_scores)) if all_1m_scores else np.nan

    print(f"  SUMMARY [{obj}]:")
    print(f"    All-mask:  Spear(Dice)={mean_sp:.3f} | SurfDice={mean_ssp:.3f} | Lost={mean_lost:.4f} | Map @5%={100*mean_rec[0.05]:.1f}% @10%={100*mean_rec[0.10]:.1f}% @20%={100*mean_rec[0.20]:.1f}%")
    if eval_sub3:
        print(f"    3-mask:    Spear(Dice)={np.mean(all_sub3_sp):.3f} | Lost={np.mean(all_sub3_lost):.4f}")
    if eval_1_2:
        print(f"    2-mask:    Pairwise Acc={100*np.mean(all_2m_acc):.1f}%")
        print(f"    1-mask:    Spear(Dice)={mean_sp1:.3f} | Spot AUROC={spot1:.3f} | Map @5%={100*mean_rec1[0.05]:.1f}% @10%={100*mean_rec1[0.10]:.1f}% @20%={100*mean_rec1[0.20]:.1f}%")

    # WL006 & WL007 sanity check for placenta
    wl_check = {}
    if obj == "placenta" and check_wl006:
        for wid in ("WL006", "WL007"):
            img = tifffile.imread(glob.glob(str(root / f"image/{wid}.tif*"))[0])
            seg_paths = sorted(glob.glob(str(root / f"segmentations/{wid}_pred_*.tif*")))
            ms = [(tifffile.imread(p) > 0).astype(np.uint8) for p in seg_paths]
            sizes = [float(m.mean()) for m in ms]
            o = judge_fn(img, ms, "placenta")
            ranks = [m["rank_score"] for m in o["masks"]]
            top2_idx = np.argsort(-np.array(ranks))[:2]
            top2_sizes = [sizes[i] for i in top2_idx]
            wl_check[wid] = dict(top2_sizes=top2_sizes, verdict=o["verdict"]["balanced"], big_first=all(s > 0.5 for s in top2_sizes))
            print(f"    Sanity {wid}: top-2 mask sizes={[round(s, 3) for s in top2_sizes]} (big_first={wl_check[wid]['big_first']}, verdict={o['verdict']['balanced']})")

    return dict(
        mean_sp=mean_sp, mean_ssp=mean_ssp, mean_lost=mean_lost, mean_rec=mean_rec,
        sub3_sp=float(np.mean(all_sub3_sp)) if all_sub3_sp else np.nan,
        sub3_lost=float(np.mean(all_sub3_lost)) if all_sub3_lost else np.nan,
        pair2_acc=float(np.mean(all_2m_acc)) if all_2m_acc else np.nan,
        mean_sp1=mean_sp1, spot1=spot1, mean_rec1=mean_rec1,
        wl_check=wl_check, volumes=vol_reports,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--judge", required=True, help="module:fn or path.py:fn")
    ap.add_argument("--tasks", default="torture,lamella,vesicle,placenta")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--no-1-2", action="store_true", help="Skip slow 1-mask and 2-mask loops")
    ap.add_argument("--no-sub3", action="store_true", help="Skip 3D 3-mask subsamples")
    ap.add_argument("--out", default=None, help="Optional JSON output path")
    args = ap.parse_args()

    tasks = [t.strip() for t in args.tasks.split(",") if t.strip()]
    judge_fn = load_judge(args.judge)
    print(f"Evaluating judge: {args.judge}")
    print(f"MASKCHECK_MODELS={os.environ.get('MASKCHECK_MODELS', '(unset)')}")

    summary = {"judge": args.judge}
    if "torture" in tasks:
        summary["torture"] = run_torture_tests(judge_fn)
    if "lamella" in tasks:
        summary["lamella"] = run_lamella_eval(args.judge, workers=args.workers, eval_1_2=not args.no_1_2)
    if "vesicle" in tasks:
        summary["vesicle"] = run_3d_eval(judge_fn, "vesicle", eval_1_2=not args.no_1_2, eval_sub3=not args.no_sub3)
    if "placenta" in tasks:
        summary["placenta"] = run_3d_eval(judge_fn, "placenta", eval_1_2=not args.no_1_2, eval_sub3=not args.no_sub3)

    if args.out:
        pathlib.Path(args.out).write_text(json.dumps(summary, indent=2, default=str))
        print(f"\nSaved report to {args.out}")


if __name__ == "__main__":
    main()
