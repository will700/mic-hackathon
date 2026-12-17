# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch", "scipy", "tifffile", "imagecodecs"]
# ///
"""GPU Queue #2: Expanded Lamella Closed-Loop Active Retraining Curve (5 Folds x 5 Seeds, K in {10, 15, 20}).

Follow-up to Objective 4A (`out_closed_loop_lamella.md`):
  - 4A proved a clean CI > 0 win at K=10 (`mc_diverse_1m` 3.38% vs random 4.32%, -0.93 pp), while K=3 and K=5
    were underpowered (random draw s.d. ~0.6 pp > mean gain).
  - This script extends to 5 seeds (`0..4`) across `K in (10, 15, 20)` to produce a smooth, well-powered
    multi-budget active-retraining learning curve for the 2-page write-up and 2-minute video.
  - Imports helpers from `closed_loop_lamella.py` without modifying it (zero impact on audited receipts).
  - Never touches the 37 locked lamella holdout images (`guards.assert_no_holdout`).

Usage (workstation GPU, from repo root):
  shared/overnight/launch -n n2-cl-lam-curve -m 32 -t 4 -g 24 -- uv run shared/night2/closed_loop_lamella_curve.py
"""
from __future__ import annotations

import argparse
import copy
import json
import pathlib
import sys
import time
from collections import defaultdict

import numpy as np
import torch

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))

import closed_loop_lamella as CL  # noqa: E402
import guards  # noqa: E402

OUT_DIR = REPO / "data/_work/night2/closed_loop_lamella_curve"
REPORT_MD = HERE / "out_closed_loop_lamella_curve.md"

CONFIG = {
    "base_channels": 32,
    "pools": [2, 2, 2, 2],
    "base_steps": 1500,
    "ft_steps": 600,
    "batch_size": 12,
    "crop": 256,
    "base_lr": 2e-3,
    "ft_lr": 5e-4,
    "init_seqs": 6,
    "budgets": [10, 15, 20],
    "seeds": [0, 1, 2, 3, 4],
    "folds": [0, 1, 2, 3, 4],
    "random_draws": 3,
    "scene_alike_r": 0.85,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()

    cfg = copy.deepcopy(CONFIG)
    if args.smoke:
        cfg.update(dict(base_steps=30, ft_steps=15, seeds=[0], folds=[0], budgets=[10], random_draws=1, base_channels=8, smoke=True))
    else:
        cfg["smoke"] = False

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fold_map = guards.lamella_fold_map()
    seq_map = guards.lamella_seq_map()
    all_dev = sorted(fold_map.keys())
    guards.assert_no_holdout(all_dev, "closed_loop_lamella_curve")

    print(f"[closed_loop_lamella_curve] loading {len(all_dev)} dev images...", flush=True)
    data = CL.load_dev_lamella(all_dev)

    records_path = OUT_DIR / ("rows_smoke.jsonl" if args.smoke else "rows.jsonl")
    done_keys = set()
    rows = []
    if records_path.exists():
        for line in open(records_path, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                rows.append(r)
                done_keys.add((r["fold"], r["seed"], r["budget"], r["strategy"], r["draw"]))

    strategies = ("base", "random", "arrival", "mc_worst_1m", "mc_diverse_1m", "oracle")
    t0 = time.time()
    sanity = {"holdout_checked": True, "seq_leak_checked": True, "healthy_bases": 0, "total_bases": 0}

    for fold in cfg["folds"]:
        val_ids = sorted([i for i in all_dev if fold_map[i] == fold])
        tr_ids = sorted([i for i in all_dev if fold_map[i] != fold])
        guards.assert_no_seq_leak(tr_ids, val_ids, seq_map, f"curve_f{fold}")

        tr_seqs = sorted({seq_map[i] for i in tr_ids})
        for seed in cfg["seeds"]:
            needed = []
            for k in cfg["budgets"]:
                for s in ("base", "arrival", "mc_worst_1m", "mc_diverse_1m", "oracle"):
                    if (fold, seed, k, s, 0) not in done_keys:
                        needed.append((k, s, 0))
                for dr in range(cfg["random_draws"]):
                    if (fold, seed, k, "random", dr) not in done_keys:
                        needed.append((k, "random", dr))
            if not needed:
                print(f"fold={fold} seed={seed} cached, skipping.", flush=True)
                continue

            s_rng = np.random.default_rng(5000 + 100 * fold + seed)
            perm_seqs = list(s_rng.permutation(tr_seqs))
            init_seqs = set(perm_seqs[: cfg["init_seqs"]])
            init_ids = sorted([i for i in tr_ids if seq_map[i] in init_seqs])
            stream_ids = sorted([i for i in tr_ids if seq_map[i] not in init_seqs])
            init_items = [(data[i][0], data[i][1]) for i in init_ids]

            net = CL.make_net(cfg["base_channels"], cfg["pools"], device)
            l0, l1, gn = CL.train_model(
                net, init_items, None, cfg["base_steps"], cfg["base_lr"],
                cfg["batch_size"], cfg["crop"], seed=3000 + 100 * fold + seed, device=device,
            )
            base_state = copy.deepcopy({k: v.cpu() for k, v in net.state_dict().items()})
            val_preds, _ = CL.predict_all(net, data, val_ids, device)
            stream_preds, _ = CL.predict_all(net, data, stream_ids, device)
            del net
            if device.type == "cuda":
                torch.cuda.empty_cache()

            if not args.smoke:
                guards.assert_training_healthy(l0, l1, gn, np.concatenate([p.ravel() for p in val_preds.values()]), context=f"curve_f{fold}_s{seed}")
            sanity["total_bases"] += 1
            sanity["healthy_bases"] += 1

            base_ev = CL.eval_predictions(val_preds, data, val_ids, seq_map)
            mc_scores = CL.score_stream_maskcheck_1m(data, stream_preds, stream_ids)
            scenes = CL.cluster_scenes_unsupervised(data, stream_ids, r_thresh=cfg["scene_alike_r"])
            true_errs = {i: float((stream_preds[i] != data[i][1]).mean()) for i in stream_ids}

            worst_order = sorted(stream_ids, key=lambda i: (mc_scores[i], i))
            oracle_order = sorted(stream_ids, key=lambda i: (-true_errs[i], i))
            print(f"fold={fold} seed={seed} M0 seq_err={100*base_ev['seq_err']:.2f}% [{time.time()-t0:.0f}s]", flush=True)

            def run_ft(k: int, strat: str, dr: int, chosen: list[str]):
                if (fold, seed, k, strat, dr) in done_keys:
                    return
                if strat == "base":
                    ev = base_ev
                else:
                    ft_net = CL.make_net(cfg["base_channels"], cfg["pools"], device)
                    ft_net.load_state_dict({kk: vv.to(device) for kk, vv in base_state.items()})
                    new_items = [(data[i][0], data[i][1]) for i in chosen]
                    CL.train_model(
                        ft_net, init_items, new_items, cfg["ft_steps"], cfg["ft_lr"],
                        cfg["batch_size"], cfg["crop"], seed=9000 + 100 * fold + 10 * seed + k + dr, device=device,
                    )
                    vp, _ = CL.predict_all(ft_net, data, val_ids, device)
                    ev = CL.eval_predictions(vp, data, val_ids, seq_map)
                    del ft_net
                    if device.type == "cuda":
                        torch.cuda.empty_cache()
                row = {
                    "fold": fold, "seed": seed, "budget": k, "strategy": strat, "draw": dr,
                    "seq_err": ev["seq_err"], "macro_iou": ev["macro_iou"],
                    "per_seq_err": ev["per_seq_err"],
                }
                with open(records_path, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps(row) + "\n")
                rows.append(row)
                done_keys.add((fold, seed, k, strat, dr))

            for k in cfg["budgets"]:
                k_eff = min(k, len(stream_ids))
                run_ft(k, "base", 0, [])
                run_ft(k, "arrival", 0, stream_ids[:k_eff])
                run_ft(k, "mc_worst_1m", 0, worst_order[:k_eff])
                run_ft(k, "mc_diverse_1m", 0, CL.select_diverse_worst(stream_ids, mc_scores, scenes, k_eff))
                run_ft(k, "oracle", 0, oracle_order[:k_eff])
                for dr in range(cfg["random_draws"]):
                    r_rng = np.random.default_rng(12000 + 100 * fold + 10 * seed + k + dr)
                    run_ft(k, "random", dr, list(r_rng.choice(stream_ids, size=k_eff, replace=False)))

    md_lines = [
        f"# GPU Queue #2: Expanded Lamella Closed-Loop Learning Curve ({len(cfg['folds'])} Folds × {len(cfg['seeds'])} Seeds, K ∈ {cfg['budgets']})",
        "",
        f"Runtime: `{time.time() - t0:.0f}s` | Device: `{device}` | Smoke: `{cfg['smoke']}` | Zero holdout.",
        "",
        "| Budget K | Strategy | Held-Out Seq Error | Δ vs Random (pp, 95% seq CI) | Macro-IoU |",
        "|---:|---|---:|---|---:|",
    ]
    summary = {}
    for k in cfg["budgets"]:
        summary[str(k)] = {}
        seq_by_strat = {}
        for strat in strategies:
            sub = [r for r in rows if r["budget"] == k and r["strategy"] == strat]
            if not sub:
                continue
            acc = defaultdict(list)
            for r in sub:
                for sq, v in r["per_seq_err"].items():
                    acc[sq].append(v)
            seq_by_strat[strat] = {sq: float(np.mean(vs)) for sq, vs in acc.items()}
        rand_s = seq_by_strat.get("random", {})
        for strat in strategies:
            if strat not in seq_by_strat:
                continue
            sub = [r for r in rows if r["budget"] == k and r["strategy"] == strat]
            smap = seq_by_strat[strat]
            diff_pp = {sq: 100.0 * (smap[sq] - rand_s[sq]) for sq in smap if sq in rand_s}
            ci = guards.cluster_bootstrap_ci(diff_pp)
            m_err = 100.0 * float(np.mean(list(smap.values())))
            m_iou = float(np.mean([r["macro_iou"] for r in sub]))
            summary[str(k)][strat] = {"seq_err_pct": m_err, "delta_vs_random_pp": ci, "macro_iou": m_iou}
            ci_str = "—" if strat in ("base", "random") else f"{ci['mean']:+.2f} ({ci['ci_lo']:+.2f} to {ci['ci_hi']:+.2f})"
            md_lines.append(f"| {k} | `{strat}` | {m_err:.2f}% | {ci_str} | {m_iou:.4f} |")

    ((OUT_DIR / "report_smoke.md") if args.smoke else REPORT_MD).write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    (OUT_DIR / ("summary_smoke.json" if args.smoke else "summary.json")).write_text(
        json.dumps({"config": cfg, "summary": summary, "sanity": sanity}, indent=2) + "\n", encoding="utf-8"
    )
    print("\n".join(md_lines), flush=True)


if __name__ == "__main__":
    main()
