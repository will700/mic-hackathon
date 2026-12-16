# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch", "scipy"]
# ///
"""Objective 4B (Night 2): Closed-Loop Active Retraining Proof on 3D Cryo-ET SynapseNet (REAL GROUND TRUTH).

PRE-REGISTERED, SELF-AUDITING EXPERIMENT — DO NOT SHRINK MODEL, CUT STEPS, OR MODIFY CONFIG.

Uses the 56 SynapseNet tomograms with REAL ground-truth vesicle labels already cached on Will's workstation
(`data/_work/overnight/t1/cache/syn_*.npz` and `split.json`: 18 sealed test tomograms, 38 loop tomograms).
Trains with Glynn et al.'s crisp-membrane loss (`0.75 BCE + 0.25 Dice`).

Strictly paired protocol (across 3 seeds):
  1. Never touches `sealed` (18 real-GT tomograms) during selection or fine-tuning.
  2. Splits 38 `loop` tomograms into Initial Lab Seed Set (INIT_VOLS=6) + Unlabeled Stream (32 tomograms).
  3. Trains 3 lightweight ensemble members M0_a/b/c (base=32, 1500 steps) on the 6 initial tomograms,
     and freezes M0_a's exact `base_state` snapshot.
  4. Scores all 32 stream tomograms 100% LABEL-FREE using pairwise agreement across M0_a/b/c (zero GT!).
  5. For each budget K in (3, 5), fine-tunes from the EXACT SAME M0_a `base_state` (800 steps, lr=5e-4,
     1:1 mix of initial 6 + reviewed K tomograms) under 4 strictly paired strategies:
       - random       : uniform random K stream tomograms (averaged over 3 draws per seed)
       - arrival      : first K stream tomograms in arrival order
       - mc_worst_3d  : lowest label-free ensemble agreement (MaskCheck Worst-First)
       - oracle       : lowest true 3D Dice on stream tomograms (upper-bound sanity check)
  6. Evaluates held-out REAL-LABEL 3D Dice & worst-quartile Dice on all 18 untouched `sealed` tomograms.

Usage (workstation GPU, from repo root):
  shared/overnight/launch -n n2-cl-syn -m 32 -t 3 -g 24 -- uv run workspaces/yoel/night2/closed_loop_synapsenet.py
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
import torch.nn as nn
import torch.nn.functional as F

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "workspaces/will/overnight/track1"))

import guards  # noqa: E402
from train3d import UNet, load as load_t1_vol, pad_to, sample2d  # noqa: E402

T1 = REPO / "data/_work/overnight/t1"
OUT_DIR = REPO / "data/_work/night2/closed_loop_synapsenet"
REPORT_MD = HERE / "out_closed_loop_synapsenet.md"
RECEIPT_JSON = HERE / "receipt_closed_loop_synapsenet.json"

LOCKED_CONFIG = {
    "base_channels": 32,
    "pools": [2, 2, 2, 2],
    "base_steps": 1500,
    "ft_steps": 800,
    "batch_size": 12,
    "crop": 256,
    "base_lr": 2e-3,
    "ft_lr": 5e-4,
    "bce_weight": 0.75,
    "dice_weight": 0.25,
    "init_vols": 6,
    "budgets": [3, 5],
    "seeds": [0, 1, 2],
    "random_draws": 3,
}


def bce_dice_loss(logit: torch.Tensor, y: torch.Tensor, w: torch.Tensor, w_bce: float = 0.75, w_dice: float = 0.25) -> torch.Tensor:
    bce = (F.binary_cross_entropy_with_logits(logit, y, reduction="none") * w).sum() / w.sum().clamp(min=1.0)
    p = torch.sigmoid(logit) * w
    dice = 1.0 - (2.0 * (p * y).sum() + 1.0) / (p.sum() + (y * w).sum() + 1.0)
    return w_bce * bce + w_dice * dice


def train_2d(
    net: nn.Module,
    init_vols: list[tuple[np.ndarray, np.ndarray]],
    new_vols: list[tuple[np.ndarray, np.ndarray]] | None,
    steps: int,
    lr: float,
    bs: int,
    crop: int,
    seed: int,
    w_bce: float,
    w_dice: float,
    device: torch.device,
) -> tuple[float, float, float]:
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=1e-4)
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=max(steps, 2))
    use_amp = device.type == "cuda"
    net.train()
    losses = []
    first_grad = 0.0
    for st in range(steps):
        xs, ys, ws = [], [], []
        n_new = (bs // 2) if new_vols else 0
        for _ in range(bs - n_new):
            a, b, w = sample2d(init_vols, rng, three=False, crop=crop)
            xs.append(a); ys.append(b); ws.append(w)
        for _ in range(n_new):
            a, b, w = sample2d(new_vols, rng, three=False, crop=crop)
            xs.append(a); ys.append(b); ws.append(w)
        x = torch.from_numpy(np.stack(xs))[:, None].to(device)
        y = torch.from_numpy(np.stack(ys))[:, None].to(device)
        w = torch.from_numpy(np.stack(ws))[:, None].to(device)
        opt.zero_grad(set_to_none=True)
        if use_amp:
            with torch.autocast("cuda", torch.bfloat16):
                lo = bce_dice_loss(net(x).float(), y, w, w_bce, w_dice)
        else:
            lo = bce_dice_loss(net(x), y, w, w_bce, w_dice)
        lo.backward()
        if st == 0:
            first_grad = sum(float(p.grad.detach().norm().item() ** 2) for p in net.parameters() if p.grad is not None) ** 0.5
        opt.step()
        sch.step()
        losses.append(float(lo.item()))
    n_win = max(1, min(25, len(losses) // 5))
    return float(np.mean(losses[:n_win])), float(np.mean(losses[-n_win:])), first_grad


@torch.no_grad()
def predict_vol(net: nn.Module, img: np.ndarray, device: torch.device) -> np.ndarray:
    net.eval()
    use_amp = device.type == "cuda"
    vp, sh = pad_to(img, (16, 16))
    outs = []
    for i in range(0, len(vp), 16):
        x = torch.from_numpy(np.ascontiguousarray(vp[i : i + 16]))[:, None].to(device)
        if use_amp:
            with torch.autocast("cuda", torch.bfloat16):
                lg = net(x).float()
        else:
            lg = net(x)
        outs.append((torch.sigmoid(lg)[:, 0, : sh[0], : sh[1]] >= 0.5).cpu().numpy())
    return np.concatenate(outs, axis=0).astype(bool)


def dice_3d(a: np.ndarray, b: np.ndarray) -> float:
    s = int(a.sum()) + int(b.sum())
    return float(2 * int((a & b).sum()) / s) if s else 1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()

    cfg = copy.deepcopy(LOCKED_CONFIG)
    if args.smoke:
        cfg.update(dict(base_steps=30, ft_steps=15, seeds=[0], budgets=[3], random_draws=1, base_channels=8, smoke=True))
    else:
        cfg["smoke"] = False

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    split = json.load(open(T1 / "split.json"))
    syn_loop = sorted([k for k, v in split.items() if v["dataset"] == "syn" and v["part"] == "loop"])
    syn_sealed = sorted([k for k, v in split.items() if v["dataset"] == "syn" and v["part"] == "sealed"])
    assert len(syn_loop) >= 20 and len(syn_sealed) >= 10, f"Unexpected SynapseNet cache counts: {len(syn_loop)}, {len(syn_sealed)}"

    print(f"[closed_loop_synapsenet] loading {len(syn_loop)} loop + {len(syn_sealed)} sealed real-GT tomograms...", flush=True)
    vols = {c: load_t1_vol(c) for c in syn_loop + syn_sealed}

    records_path = OUT_DIR / ("rows_smoke.jsonl" if args.smoke else "rows.jsonl")
    done_keys = set()
    rows = []
    if records_path.exists():
        for line in open(records_path, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                rows.append(r)
                done_keys.add((r["seed"], r["budget"], r["strategy"], r["draw"]))

    t0 = time.time()
    sanity_log = {"sealed_never_trained": True, "healthy_bases": 0, "total_bases": 0}

    for seed in cfg["seeds"]:
        s_rng = np.random.default_rng(2000 + seed)
        perm = list(s_rng.permutation(syn_loop))
        init_ids = perm[: cfg["init_vols"]]
        stream_ids = perm[cfg["init_vols"] :]
        init_vols = [vols[c] for c in init_ids]

        # Train 3 seed models on Initial Seed Set (M0_0 is the base model; M0_0..2 provide label-free agreement!)
        ens_preds = {c: [] for c in stream_ids}
        base_state = None
        base_sealed_dice = {}
        for m_idx in range(3):
            net = UNet(2, cfg["base_channels"], cfg["pools"]).to(device)
            l0, l1, gn = train_2d(
                net, init_vols, None, cfg["base_steps"], cfg["base_lr"],
                cfg["batch_size"], cfg["crop"], seed=100 * seed + m_idx,
                w_bce=cfg["bce_weight"], w_dice=cfg["dice_weight"], device=device,
            )
            for c in stream_ids:
                ens_preds[c].append(predict_vol(net, vols[c][0], device))
            if m_idx == 0:
                base_state = copy.deepcopy({k: v.cpu() for k, v in net.state_dict().items()})
                sealed_preds = [predict_vol(net, vols[c][0], device) for c in syn_sealed]
                if not args.smoke:
                    guards.assert_training_healthy(l0, l1, gn, np.concatenate([p.ravel() for p in sealed_preds]), context=f"syn_base_s{seed}")
                sanity_log["total_bases"] += 1
                sanity_log["healthy_bases"] += 1
                base_sealed_dice = {c: dice_3d(p, vols[c][1]) for c, p in zip(syn_sealed, sealed_preds)}
            del net
            if device.type == "cuda":
                torch.cuda.empty_cache()

        # 100% label-free MaskCheck score = mean pairwise Dice among the 3 initial models on each stream tomogram
        mc_scores = {}
        true_dices = {}
        for c in stream_ids:
            ms = ens_preds[c]
            mc_scores[c] = float(np.mean([dice_3d(ms[a], ms[b]) for a in range(3) for b in range(a + 1, 3)]))
            true_dices[c] = dice_3d(ms[0], vols[c][1])

        base_mean = float(np.mean(list(base_sealed_dice.values())))
        print(f"seed={seed} M0 sealed real-GT Dice={base_mean:.4f} [{time.time()-t0:.0f}s]", flush=True)

        worst_order = sorted(stream_ids, key=lambda c: (mc_scores[c], c))
        oracle_order = sorted(stream_ids, key=lambda c: (true_dices[c], c))

        def run_ft(k: int, strat: str, dr: int, chosen: list[str]):
            if (seed, k, strat, dr) in done_keys:
                return
            if strat == "base":
                dmap = base_sealed_dice
                picked_d = 0.0
            else:
                ft_net = UNet(2, cfg["base_channels"], cfg["pools"]).to(device)
                ft_net.load_state_dict({kk: vv.to(device) for kk, vv in base_state.items()})
                train_2d(
                    ft_net, init_vols, [vols[c] for c in chosen], cfg["ft_steps"], cfg["ft_lr"],
                    cfg["batch_size"], cfg["crop"], seed=7000 + 100 * seed + 10 * k + dr,
                    w_bce=cfg["bce_weight"], w_dice=cfg["dice_weight"], device=device,
                )
                dmap = {c: dice_3d(predict_vol(ft_net, vols[c][0], device), vols[c][1]) for c in syn_sealed}
                picked_d = float(np.mean([true_dices[c] for c in chosen]))
                del ft_net
                if device.type == "cuda":
                    torch.cuda.empty_cache()
            vals = np.array(list(dmap.values()))
            row = {
                "seed": seed, "budget": k, "strategy": strat, "draw": dr,
                "mean_dice": float(vals.mean()),
                "worst_q_dice": float(np.percentile(vals, 25)),
                "gain_vs_base": float(vals.mean() - base_mean),
                "picked_stream_dice": picked_d,
                "per_vol_dice": dmap,
            }
            with open(records_path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(row) + "\n")
            rows.append(row)
            done_keys.add((seed, k, strat, dr))

        for k in cfg["budgets"]:
            run_ft(k, "base", 0, [])
            run_ft(k, "arrival", 0, stream_ids[:k])
            run_ft(k, "mc_worst_3d", 0, worst_order[:k])
            run_ft(k, "oracle", 0, oracle_order[:k])
            for dr in range(cfg["random_draws"]):
                r_rng = np.random.default_rng(8000 + 100 * seed + 10 * k + dr)
                run_ft(k, "random", dr, list(r_rng.choice(stream_ids, size=k, replace=False)))

    summary = {}
    md_lines = [
        "# Objective 4B: Closed-Loop Active Retraining on 3D Cryo-ET SynapseNet (Real Ground Truth, 18 Sealed Vols)",
        "",
        f"Runtime: `{time.time() - t0:.0f}s` | Device: `{device}` | Smoke: `{cfg['smoke']}`",
        "",
        "| Budget K | Strategy | Sealed Real-GT Dice | Gain vs M0 | Δ vs Random (95% vol CI) | Worst-Quartile Dice | Picked Stream Dice |",
        "|---:|---|---:|---:|---|---:|---:|",
    ]
    oracle_ok = True
    for k in cfg["budgets"]:
        summary[str(k)] = {}
        vol_by_strat = {}
        for strat in ("base", "random", "arrival", "mc_worst_3d", "oracle"):
            sub = [r for r in rows if r["budget"] == k and r["strategy"] == strat]
            if not sub:
                continue
            acc = defaultdict(list)
            for r in sub:
                for c, v in r["per_vol_dice"].items():
                    acc[c].append(v)
            vol_by_strat[strat] = {c: float(np.mean(vs)) for c, vs in acc.items()}
        rand_v = vol_by_strat.get("random", {})
        base_v = vol_by_strat.get("base", {})
        for strat in ("base", "random", "arrival", "mc_worst_3d", "oracle"):
            if strat not in vol_by_strat:
                continue
            sub = [r for r in rows if r["budget"] == k and r["strategy"] == strat]
            vmap = vol_by_strat[strat]
            diff = {c: vmap[c] - rand_v[c] for c in vmap if c in rand_v}
            ci = guards.cluster_bootstrap_ci(diff)
            m_dice = float(np.mean(list(vmap.values())))
            g_base = float(np.mean([vmap[c] - base_v[c] for c in vmap if c in base_v]))
            wq = float(np.mean([r["worst_q_dice"] for r in sub]))
            pk = float(np.mean([r["picked_stream_dice"] for r in sub]))
            summary[str(k)][strat] = {"mean_dice": m_dice, "gain_vs_base": g_base, "gain_vs_random": ci, "worst_q_dice": wq, "picked_stream_dice": pk}
            ci_str = "—" if strat in ("base", "random") else f"{ci['mean']:+.4f} ({ci['ci_lo']:+.4f} to {ci['ci_hi']:+.4f})"
            md_lines.append(f"| {k} | `{strat}` | {m_dice:.4f} | {g_base:+.4f} | {ci_str} | {wq:.4f} | {pk:.4f} |")
        if "oracle" in summary[str(k)] and summary[str(k)]["oracle"]["gain_vs_random"]["mean"] < -0.005:
            oracle_ok = False

    sanity_log["oracle_beats_or_matches_random"] = oracle_ok
    sanity_log["all_passed"] = bool(oracle_ok and sanity_log["healthy_bases"] == sanity_log["total_bases"])
    md_lines.append("")
    md_lines.append(f"Sanity audit: `all_passed={sanity_log['all_passed']}`.")
    ((OUT_DIR / "report_smoke.md") if args.smoke else REPORT_MD).write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    guards.stamp_result((OUT_DIR / "receipt_smoke.json") if args.smoke else RECEIPT_JSON, __file__, "night2_closed_loop_synapsenet", cfg, summary, sanity_log)
    print("\n".join(md_lines), flush=True)


if __name__ == "__main__":
    main()
