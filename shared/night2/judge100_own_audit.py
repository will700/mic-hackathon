# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch", "onnxruntime", "tifffile", "imagecodecs", "scipy"]
# ///
"""Track 0.4 (Night 2, GPU/CPU, ~15 min): Fred's Overfitting Audit on Will's `judge100` vs Zero-NN Judge v6!

PRE-REGISTERED, SELF-AUDITING EXPERIMENT — ANSWERS "WHY WE DON'T SHIP A SUPERVISED NN JUDGE."

Tests Will's `judge100` (`workspaces/will/judge100/judge_learned.py`, trained on proofread vs model_1..3)
on pools sampled strictly from our **8 own trained lamella fold models** (`data/_work/overnight/t1/lam/`)
with ZERO `model_1..3` in the test pool:
  1. 4-mask proofread picking: `{proofread, own_a, own_b, own_c}` -> does `judge100` hold ~83% or collapse?
  2. 3-mask real-lab model pool: `{own_a, own_b, own_c}` -> pixels lost vs zero-NN `judge_v6 @ 113ece8b`!

NEVER touches the 37 locked lamella holdout images (hard-asserted via guards.py).

Usage (workstation, from repo root):
  shared/overnight/launch -n n2-j100-audit -m 32 -t 1 -g 16 -- uv run shared/night2/judge100_own_audit.py
"""
from __future__ import annotations

import argparse
import csv
import pathlib
import sys
import time
from collections import defaultdict

import numpy as np
import tifffile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "shared/app"))
sys.path.insert(0, str(REPO / "workspaces/yoel/judge-audit"))
sys.path.insert(0, str(REPO / "workspaces/will/judge100"))

import guards  # noqa: E402
import judge_v6 as j6  # noqa: E402

T1_LAM = REPO / "data/_work/overnight/t1/lam"
OUT_DIR = REPO / "data/_work/night2/judge100_audit"
REPORT_MD = HERE / "out_judge100_own_audit.md"
RECEIPT_JSON = HERE / "receipt_judge100_own_audit.json"

OWN_RECIPES = ["l_s0", "l_s1", "l_short", "l_small", "l_lowres", "l_8bit", "l_few", "l_noaug"]
LOCKED_CONFIG = {"n_draws_per_img": 3, "seed": 20261216, "recipes": OWN_RECIPES}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    cfg = dict(LOCKED_CONFIG, smoke=bool(args.smoke))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    if not T1_LAM.exists():
        raise FileNotFoundError(f"Workstation own-model lamella cache not found at {T1_LAM}; run on Will's workstation.")

    import judge_learned as jl  # noqa: E402

    split = guards.load_lamella_split()
    dev_ids = sorted(split["dev"])
    guards.assert_no_holdout(dev_ids, "judge100_own_audit")
    seq_of = guards.lamella_seq_map()
    if args.smoke:
        dev_ids = dev_ids[:6]

    data_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/data.csv"))}
    key_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/key.csv"))}
    rng = np.random.default_rng(cfg["seed"])

    v6_4m_seq, j100_4m_seq = defaultdict(list), defaultdict(list)
    v6_3m_lost_seq, j100_3m_lost_seq, rand_3m_lost_seq = defaultdict(list), defaultdict(list), defaultdict(list)

    for iid in dev_ids:
        r, k = data_rows[iid], key_rows[iid]
        raw = tifffile.imread(REPO / "data/fibsem" / r["image"])
        inv = {k[c]: f"label_{c}" for c in ("A", "B", "C", "D")}
        truth = tifffile.imread(REPO / "data/fibsem" / r[inv["proofread"]]).astype(np.uint8)
        H, W = truth.shape

        own_masks = {}
        for rn in OWN_RECIPES:
            p = T1_LAM / f"{iid}__{rn}.npz"
            if p.exists():
                m = np.load(p)["label"].astype(np.uint8)
                # Upsample half-res 512x768 own-model masks cleanly to native 1024x1536
                if m.shape != (H, W):
                    m = m.repeat(2, axis=0).repeat(2, axis=1)[:H, :W]
                own_masks[rn] = m
        avail = sorted(own_masks.keys())
        if len(avail) < 3:
            continue
        sq = seq_of[iid]

        for _ in range(1 if args.smoke else cfg["n_draws_per_img"]):
            pick3 = list(rng.choice(avail, size=3, replace=False))
            # 1) 4-mask proofread picking on UNSEEN model families (zero model_1..3!)
            pool4 = [truth] + [own_masks[n] for n in pick3]
            perm = rng.permutation(4)
            shuf4 = [pool4[p] for p in perm]
            gt_pos = int(np.flatnonzero(perm == 0)[0])

            out_v6 = j6.judge_v6_no_models(raw, shuf4, object="lamella")
            out_j100 = jl.judge_with_learned_pick(raw, shuf4, object="lamella")
            v6_4m_seq[sq].append(int(np.argmax([m["rank_score"] for m in out_v6["masks"]]) == gt_pos))
            j100_4m_seq[sq].append(int(np.argmax([m["rank_score"] for m in out_j100["masks"]]) == gt_pos))

            # 2) 3-mask own-model-only lab pool (no proofread)
            pool3 = [own_masks[n] for n in pick3]
            errs3 = [float((m != truth).mean()) for m in pool3]
            best_e = min(errs3)
            o3_v6 = j6.judge_v6_no_models(raw, pool3, object="lamella")
            o3_j100 = jl.judge_with_learned_pick(raw, pool3, object="lamella")
            p_v6 = int(np.argmax([m["rank_score"] for m in o3_v6["masks"]]))
            p_j100 = int(np.argmax([m["rank_score"] for m in o3_j100["masks"]]))
            v6_3m_lost_seq[sq].append(errs3[p_v6] - best_e)
            j100_3m_lost_seq[sq].append(errs3[p_j100] - best_e)
            rand_3m_lost_seq[sq].append(float(np.mean(errs3)) - best_e)

    v6_4m = {s: float(np.mean(v)) for s, v in v6_4m_seq.items()}
    j100_4m = {s: float(np.mean(v)) for s, v in j100_4m_seq.items()}
    diff_4m = {s: 100.0 * (j100_4m[s] - v6_4m[s]) for s in v6_4m}

    v6_3m = {s: 100.0 * float(np.mean(v)) for s, v in v6_3m_lost_seq.items()}
    j100_3m = {s: 100.0 * float(np.mean(v)) for s, v in j100_3m_lost_seq.items()}
    rand_3m = {s: 100.0 * float(np.mean(v)) for s, v in rand_3m_lost_seq.items()}
    diff_3m = {s: j100_3m[s] - v6_3m[s] for s in v6_3m}

    metrics = {
        "4m_v6_seq": guards.cluster_bootstrap_ci(v6_4m),
        "4m_j100_seq": guards.cluster_bootstrap_ci(j100_4m),
        "4m_j100_minus_v6_pp": guards.cluster_bootstrap_ci(diff_4m),
        "3m_v6_lost_pct": guards.cluster_bootstrap_ci(v6_3m),
        "3m_j100_lost_pct": guards.cluster_bootstrap_ci(j100_3m),
        "3m_rand_lost_pct": guards.cluster_bootstrap_ci(rand_3m),
        "3m_j100_minus_v6_lost_pp": guards.cluster_bootstrap_ci(diff_3m),
    }
    md = [
        "# Track 0.4: Fred's Overfitting Audit — `judge100` vs Zero-NN `judge_v6` on 8 Own Lamella Models (Zero `model_1..3`)",
        "",
        f"Runtime: `{time.time() - t0:.1f}s` | Sequences: `{len(v6_4m)}` | Smoke: `{args.smoke}`",
        "",
        "| Task (Unseen Own-Model Pools) | Zero-NN `judge_v6 @ 113ece8b` | Supervised `judge100` | `judge100 - v6` (95% seq CI) |",
        "|---|---:|---:|---|",
        f"| **4-mask proofread Top-1 (per seq)** | {100*metrics['4m_v6_seq']['mean']:.1f}% | {100*metrics['4m_j100_seq']['mean']:.1f}% | "
        f"{metrics['4m_j100_minus_v6_pp']['mean']:+.1f} pp ({metrics['4m_j100_minus_v6_pp']['ci_lo']:+.1f} to {metrics['4m_j100_minus_v6_pp']['ci_hi']:+.1f}) |",
        f"| **3-mask lab pool: pixels lost (%)** (lower=better; random {metrics['3m_rand_lost_pct']['mean']:.3f}%) | "
        f"{metrics['3m_v6_lost_pct']['mean']:.3f}% | {metrics['3m_j100_lost_pct']['mean']:.3f}% | "
        f"{metrics['3m_j100_minus_v6_lost_pp']['mean']:+.3f} pp ({metrics['3m_j100_minus_v6_lost_pp']['ci_lo']:+.3f} to {metrics['3m_j100_minus_v6_lost_pp']['ci_hi']:+.3f}) |",
        "",
    ]
    sanity = {"holdout_checked": True, "zero_model_1_to_3_in_pool": True, "all_passed": len(v6_4m) > 0}
    ((OUT_DIR / "report_smoke.md") if args.smoke else REPORT_MD).write_text("\n".join(md) + "\n", encoding="utf-8")
    guards.stamp_result((OUT_DIR / "receipt_smoke.json") if args.smoke else RECEIPT_JSON, __file__, "night2_judge100_own_audit", cfg, metrics, sanity)
    print("\n".join(md), flush=True)


if __name__ == "__main__":
    main()
