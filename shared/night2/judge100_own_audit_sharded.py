# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch", "onnxruntime", "tifffile", "imagecodecs", "scipy"]
# ///
"""Track 0.4, the same computation as `judge100_own_audit.py`, split over CPU shards so that it finishes (deviation 5).

Why: `judge100_own_audit.py` runs its 396 draws one after another; `judge_with_learned_pick` runs its networks with onnxruntime on the
CPU, ~80 s per draw, so ~9 h in all: its 1 h, 3 h and 4 h runs all timed out with nothing saved. This file changes only the schedule:
  1. replays the audit's random generator in the audit's own order (same seed, same images, same skip rule, same calls) to list the
     draws exactly as the audit would make them;
  2. `--shard I --of N` judges draws I, I+N, I+2N, ... (one JSON line per draw, resumable), pinned by `taskset` to its own cores;
  3. `--merge` computes the audit's metrics with the audit's own code lines and writes `out_judge100_own_audit.md` and its receipt.
Same judges, same pools, same metrics. `--run N` starts the N shards and then merges.

Usage: shared/overnight/launch -n n2-j100-shards -m 64 -t 3 -- uv run shared/night2/judge100_own_audit_sharded.py --run 7
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import pathlib
import subprocess
import sys
import time
from collections import defaultdict

import numpy as np
import tifffile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import judge100_own_audit as A  # noqa: E402  (constants and the judge imports; its main() is not run)

guards, j6, REPO = A.guards, A.j6, A.REPO
SHARD_DIR = A.OUT_DIR / "shards"


def plan_draws():
    """The audit's loop without the judging: same order of rng calls, so the same pools."""
    cfg = dict(A.LOCKED_CONFIG, smoke=False)
    split = guards.load_lamella_split()
    dev_ids = sorted(split["dev"])
    guards.assert_no_holdout(dev_ids, "judge100_own_audit")
    rng = np.random.default_rng(cfg["seed"])
    draws = []
    for iid in dev_ids:
        avail = sorted(rn for rn in A.OWN_RECIPES if (A.T1_LAM / f"{iid}__{rn}.npz").exists())
        if len(avail) < 3:
            continue
        for d in range(cfg["n_draws_per_img"]):
            pick3 = [str(x) for x in rng.choice(avail, size=3, replace=False)]
            perm = [int(x) for x in rng.permutation(4)]
            draws.append({"i": len(draws), "iid": iid, "d": d, "pick3": pick3, "perm": perm})
    return cfg, draws


def run_shard(k: int, n: int):
    import judge_learned as jl
    _, draws = plan_draws()
    seq_of = guards.lamella_seq_map()
    data_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/data.csv"))}
    key_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/key.csv"))}
    SHARD_DIR.mkdir(parents=True, exist_ok=True)
    out = SHARD_DIR / f"shard_{k}_of_{n}.jsonl"
    done = {json.loads(l)["i"] for l in open(out)} if out.exists() else set()
    t0 = time.time()
    todo = draws[k::n]
    order = np.random.default_rng(1000 + k).permutation(len(todo))  # random order, so a partial run covers all images evenly
    for dr in (todo[j] for j in order):
        if dr["i"] in done:
            continue
        iid = dr["iid"]
        r, kr = data_rows[iid], key_rows[iid]
        raw = tifffile.imread(REPO / "data/fibsem" / r["image"])
        inv = {kr[c]: f"label_{c}" for c in ("A", "B", "C", "D")}
        truth = tifffile.imread(REPO / "data/fibsem" / r[inv["proofread"]]).astype(np.uint8)
        H, W = truth.shape
        own = {}
        for rn in dr["pick3"]:
            m = np.load(A.T1_LAM / f"{iid}__{rn}.npz")["label"].astype(np.uint8)
            if m.shape != (H, W):
                m = m.repeat(2, axis=0).repeat(2, axis=1)[:H, :W]
            own[rn] = m
        pool4 = [truth] + [own[x] for x in dr["pick3"]]
        perm = np.array(dr["perm"])
        shuf4 = [pool4[p] for p in perm]
        gt_pos = int(np.flatnonzero(perm == 0)[0])
        out_v6 = j6.judge_v6_no_models(raw, shuf4, object="lamella")
        out_j100 = jl.judge_with_learned_pick(raw, shuf4, object="lamella")
        pool3 = [own[x] for x in dr["pick3"]]
        errs3 = [float((m != truth).mean()) for m in pool3]
        o3_v6 = j6.judge_v6_no_models(raw, pool3, object="lamella")
        o3_j100 = jl.judge_with_learned_pick(raw, pool3, object="lamella")
        row = {
            "i": dr["i"], "iid": iid, "seq": seq_of[iid],
            "v6_4m": int(np.argmax([m["rank_score"] for m in out_v6["masks"]]) == gt_pos),
            "j100_4m": int(np.argmax([m["rank_score"] for m in out_j100["masks"]]) == gt_pos),
            "errs3": errs3,
            "p_v6": int(np.argmax([m["rank_score"] for m in o3_v6["masks"]])),
            "p_j100": int(np.argmax([m["rank_score"] for m in o3_j100["masks"]])),
        }
        with open(out, "a") as fh:
            fh.write(json.dumps(row) + "\n")
        print(f"shard {k}: draw {dr['i']} {iid} [{time.time() - t0:.0f}s]", flush=True)


def merge(partial: bool = False):
    cfg, draws = plan_draws()
    rows = {}
    for f in SHARD_DIR.glob("shard_*.jsonl"):
        for l in open(f):
            r = json.loads(l)
            rows[r["i"]] = r
    missing = [d["i"] for d in draws if d["i"] not in rows]
    if missing and not partial:
        sys.exit(f"MERGE REFUSED: {len(missing)} of {len(draws)} draws missing")
    n_all = len(draws)
    if partial:
        draws = [d for d in draws if d["i"] in rows]
    v6_4m_seq, j100_4m_seq = defaultdict(list), defaultdict(list)
    v6_3m_lost_seq, j100_3m_lost_seq, rand_3m_lost_seq = defaultdict(list), defaultdict(list), defaultdict(list)
    for d in draws:  # the audit's order, so lists are built in the same order
        r = rows[d["i"]]
        sq = r["seq"]
        v6_4m_seq[sq].append(r["v6_4m"])
        j100_4m_seq[sq].append(r["j100_4m"])
        errs3 = r["errs3"]; best_e = min(errs3)
        v6_3m_lost_seq[sq].append(errs3[r["p_v6"]] - best_e)
        j100_3m_lost_seq[sq].append(errs3[r["p_j100"]] - best_e)
        rand_3m_lost_seq[sq].append(float(np.mean(errs3)) - best_e)
    # ---- from here: the audit's own aggregation lines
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
        "4m_v6_img_draws": float(np.mean([rows[d["i"]]["v6_4m"] for d in draws])),
        "4m_j100_img_draws": float(np.mean([rows[d["i"]]["j100_4m"] for d in draws])),
        "n_draws": len(draws),
    }
    md = [
        "# Track 0.4: Fred's Overfitting Audit — `judge100` vs Zero-NN `judge_v6` on 8 Own Lamella Models (Zero `model_1..3`)",
        "",
        f"Computed by `judge100_own_audit_sharded.py` (same draws and metrics as `judge100_own_audit.py`, split over CPU shards; deviation 5). "
        f"Draws: `{len(draws)}` | Sequences: `{len(v6_4m)}` | Smoke: `False`",
        "",
        "| Task (Unseen Own-Model Pools) | Zero-NN `judge_v6 @ 113ece8b` | Supervised `judge100` | `judge100 - v6` (95% seq CI) |",
        "|---|---:|---:|---|",
        f"| **4-mask proofread Top-1 (per seq)** | {100*metrics['4m_v6_seq']['mean']:.1f}% | {100*metrics['4m_j100_seq']['mean']:.1f}% | "
        f"{metrics['4m_j100_minus_v6_pp']['mean']:+.1f} pp ({metrics['4m_j100_minus_v6_pp']['ci_lo']:+.1f} to {metrics['4m_j100_minus_v6_pp']['ci_hi']:+.1f}) |",
        f"| **3-mask lab pool: pixels lost (%)** (lower=better; random {metrics['3m_rand_lost_pct']['mean']:.3f}%) | "
        f"{metrics['3m_v6_lost_pct']['mean']:.3f}% | {metrics['3m_j100_lost_pct']['mean']:.3f}% | "
        f"{metrics['3m_j100_minus_v6_lost_pp']['mean']:+.3f} pp ({metrics['3m_j100_minus_v6_lost_pp']['ci_lo']:+.3f} to {metrics['3m_j100_minus_v6_lost_pp']['ci_hi']:+.3f}) |",
        "",
        f"Per draw (not per sequence): corrected first v6 {100*metrics['4m_v6_img_draws']:.1f}%, judge100 {100*metrics['4m_j100_img_draws']:.1f}%.",
        "",
    ]
    sanity = {"holdout_checked": True, "zero_model_1_to_3_in_pool": True, "all_passed": len(v6_4m) > 0}
    if partial:
        md.insert(2, f"**PARTIAL: {len(draws)} of {n_all} pre-registered draws ({len(set(d['iid'] for d in draws))} images), in random order within shards; "
                     "not the pre-registered result and no receipt.**")
        md.insert(3, "")
        (HERE / "out_judge100_own_audit_PARTIAL.md").write_text("\n".join(md) + "\n", encoding="utf-8")
        print("\n".join(md), flush=True)
        return
    A.REPORT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    guards.stamp_result(A.RECEIPT_JSON, __file__, "night2_judge100_own_audit", cfg, metrics, sanity)
    print("\n".join(md), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", type=int)
    ap.add_argument("--of", type=int)
    ap.add_argument("--run", type=int, help="start this many pinned shards, wait, merge")
    ap.add_argument("--merge", action="store_true")
    ap.add_argument("--merge-partial", action="store_true", help="metrics over the draws done so far, clearly marked, no receipt")
    ap.add_argument("--plan", action="store_true")
    a = ap.parse_args()
    if a.plan:
        cfg, draws = plan_draws(); print(len(draws), "draws;", draws[0], draws[-1]); return
    if a.shard is not None:
        run_shard(a.shard, a.of); return
    if a.merge or a.merge_partial:
        merge(partial=a.merge_partial); return
    n = a.run
    ncpu = os.cpu_count() or 16
    per = max(1, (ncpu - 8) // n)
    procs = []
    for k in range(n):
        cores = f"{k * per}-{(k + 1) * per - 1}"
        procs.append(subprocess.Popen(["taskset", "-c", cores, sys.executable, __file__, "--shard", str(k), "--of", str(n)]))
    rc = [p.wait() for p in procs]
    if any(rc):
        sys.exit(f"shards failed: {rc}")
    merge()


if __name__ == "__main__":
    main()
