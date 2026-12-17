# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "matplotlib"]
# ///
"""Night 2 figures from the cached rows and receipts (no recomputation). Writes shared/night2/figures/*.png.

Usage: uv run shared/night2/figures.py
"""
from __future__ import annotations

import collections
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
WORK = REPO / "data/_work/night2"
FIG = HERE / "figures"
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
C = {"random": "#257de0", "arrival": "#f47230", "mc": "#00b894", "mc2": "#f2a600", "mc3": "#6a4ce2", "oracle": "#6b6b6b", "base": "#9c9c9c"}


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelcolor=INK)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def _rows(name):
    p = WORK / name / "rows.jsonl"
    return [json.loads(l) for l in open(p)] if p.exists() else []


def synapsenet():
    R = _rows("closed_loop_synapsenet")
    if not R:
        return
    fail = {"syn_tr000", "syn_tr001", "syn_tr004"}
    strats = [("base", "No fine-tuning", C["base"]), ("random", "Random", C["random"]), ("arrival", "Arrival order", C["arrival"]),
              ("mc_worst_3d", "Least agreement (label-free)", C["mc"]), ("oracle", "Oracle (true worst)", C["oracle"])]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, (title, pick) in zip(axes, [("3 test tomograms the base model fails on", lambda v: v in fail),
                                        ("The other 15 test tomograms", lambda v: v not in fail)]):
        for j, k in enumerate((3, 5)):
            for i, (s, lab, col) in enumerate(strats):
                vals = [np.mean([d for v, d in r["per_vol_dice"].items() if pick(v)]) for r in R if r["budget"] == k and r["strategy"] == s]
                x = j * (len(strats) + 1) + i
                ax.bar(x, np.mean(vals), width=0.8, color=col, label=lab if (j == 0 and ax is axes[0]) else None)
                ax.text(x, np.mean(vals) + 0.01, f"{np.mean(vals):.2f}", ha="center", va="bottom", fontsize=8, color=INK)
        ax.set_xticks([2, 2 + len(strats) + 1])
        ax.set_xticklabels(["K = 3 tomograms labelled", "K = 5 tomograms labelled"])
        ax.set_title(title, fontsize=10, color=INK)
        ax.set_ylim(0, 0.9)
        _style(ax)
    axes[0].set_ylabel("Dice against real labels (mean of 3 seeds)")
    fig.legend(loc="lower center", ncol=5, frameon=False, fontsize=8)
    fig.suptitle("Closed loop, cryo-ET vesicles (SynapseNet real labels): which tomograms to label next", fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0.08, 1, 0.95))
    fig.savefig(FIG / "closed_loop_synapsenet.png", dpi=150)
    plt.close(fig)


def mitoem():
    R = _rows("closed_loop_mitoem")
    if not R:
        return
    strats = [("base", "No fine-tuning", C["base"]), ("random", "Random", C["random"]), ("arrival", "Arrival order", C["arrival"]),
              ("mc_worst_3d", "Least agreement (label-free)", C["mc"]), ("oracle", "Oracle (true worst)", C["oracle"])]
    seeds = sorted({r["seed"] for r in R})
    fig, ax = plt.subplots(figsize=(7, 4))
    for j, k in enumerate((3, 5)):
        for i, (s, lab, col) in enumerate(strats):
            # mean over seeds of each seed's mean over its draws (random has several draws per seed)
            v = np.mean([np.mean([r["mean_dice"] for r in R if r["budget"] == k and r["strategy"] == s and r["seed"] == sd]) for sd in seeds])
            x = j * (len(strats) + 1) + i
            ax.bar(x, v, width=0.8, color=col, label=lab if j == 0 else None)
            ax.text(x, v + 0.01, f"{v:.2f}", ha="center", va="bottom", fontsize=8, color=INK)
    ax.set_xticks([2, 2 + len(strats) + 1])
    ax.set_xticklabels(["K = 3 volumes labelled", "K = 5 volumes labelled"])
    ax.set_ylim(0, 0.9)
    ax.set_ylabel(f"Dice on 8 held-out volumes (mean of {len(seeds)} seeds)")
    _style(ax)
    fig.legend(loc="lower center", ncol=3, frameon=False, fontsize=8)
    fig.suptitle("Closed loop, MitoEM mitochondria (real labels): which volumes to label next", fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0.12, 1, 0.95))
    fig.savefig(FIG / "closed_loop_mitoem.png", dpi=150)
    plt.close(fig)


def lamella():
    R = _rows("closed_loop_lamella")
    if not R:
        return
    strats = [("random", "Random", C["random"]), ("arrival", "Arrival order", C["arrival"]), ("mc_worst_1m", "Worst by judge (1 mask)", C["mc"]),
              ("mc_diverse_1m", "Worst, diverse scenes", C["mc2"]), ("mc_diverse_patch", "Worst, diverse, patch fix", C["mc3"]),
              ("oracle", "Oracle (true worst)", C["oracle"])]
    units = {(r["fold"], r["seed"]) for r in R}
    fig, ax = plt.subplots(figsize=(9, 4.2))
    def seqmean(rows):  # mean over sequences of each sequence's mean error, as in out_closed_loop_lamella.md
        acc = collections.defaultdict(list)
        for r in rows:
            for sq, e in r["per_seq_err"].items():
                acc[sq].append(e)
        return 100 * float(np.mean([np.mean(v) for v in acc.values()]))
    base = seqmean([r for r in R if r["strategy"] == "base"])
    ax.axhline(base, color=C["base"], lw=1.5, ls="--")
    ax.text(3, base + 0.04, "no fine-tuning", va="bottom", fontsize=8, color=INK2)
    for s, lab, col in strats:
        ks, ms = [], []
        for k in (3, 5, 10):
            v = [r for r in R if r["strategy"] == s and r["budget"] == k]
            if v:
                ks.append(k); ms.append(seqmean(v))
        ax.plot(ks, ms, "-o", color=col, lw=2, ms=6, label=lab)
    ax.set_xticks([3, 5, 10])
    ax.set_xlabel("Images corrected and added to training (K)")
    ax.set_ylabel("Wrong pixels, held-out sequences (%)")
    ax.set_title(f"Closed loop, lamella ({len(units)} fold×seed runs): which images to correct next", fontsize=10, color=INK)
    _style(ax)
    ax.legend(frameon=False, fontsize=8, loc="center left", bbox_to_anchor=(1.0, 0.5))
    fig.tight_layout()
    fig.savefig(FIG / "closed_loop_lamella.png", dpi=150)
    plt.close(fig)


def lamella_curve():
    p = WORK / "closed_loop_lamella_curve" / "summary.json"
    if not p.exists():
        return
    S = json.load(open(p))["summary"]
    ps = WORK / "closed_loop_lamella_curve_small" / "summary.json"  # the K = 3, 5 extra (run_curve_small.py), same design
    if ps.exists():
        S = {**json.load(open(ps))["summary"], **S}
    arms = [("arrival", "Arrival order", C["arrival"]), ("mc_worst_1m", "Judge-worst (label-free)", C["mc2"]),
            ("mc_diverse_1m", "Judge-worst + diverse scenes (label-free)", C["mc"]), ("oracle", "Oracle (true worst)", C["oracle"])]
    ks = sorted(S, key=int)
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.axhline(0, color=INK2, lw=1)
    for i, (a, lab, col) in enumerate(arms):
        x = np.arange(len(ks)) + (i - 1.5) * 0.18
        d = [S[k][a]["delta_vs_random_pp"] for k in ks]
        m = np.array([v["mean"] for v in d])
        ax.errorbar(x, m, yerr=[m - [v["ci_lo"] for v in d], [v["ci_hi"] for v in d] - m], fmt="o", ms=8, color=col,
                    ecolor=col, elinewidth=2, capsize=0, label=lab)
    ax.set_xticks(range(len(ks)))
    ax.set_xticklabels([f"K = {k}" for k in ks])
    ax.set_xlabel("Images corrected and added (K)", color=INK)
    ax.set_ylabel("Wrong pixels vs random picks (pp, 95% CI)\nbelow 0 = better than random")
    _style(ax)
    fig.legend(loc="lower center", ncol=2, frameon=False, fontsize=8)
    fig.suptitle("Closed loop, lamella: 5 folds x 5 seeds, held-out sequences", fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0.12, 1, 0.95))
    fig.savefig(FIG / "closed_loop_lamella_curve.png", dpi=150)
    plt.close(fig)


def error_maps():
    p = HERE / "receipt_error_maps_zero_nn.json"
    if not p.exists():
        return
    m = json.load(open(p))["metrics"]["em34"]
    c3, c4 = m["em3_check"], m["em4_check"]
    w3 = m["em3_winner"]["name"]
    panels = [("One lamella mask", c3["baseline_5px_band"], c3[w3], "5-px border band (v6)", "EM-3 tiered map (v7)"),
              ("Three lamella masks", c4["baseline_v6_3m"], c4[m["em4_winner"]], "v6 map", "EM-4 shared-mistake map (v7)")]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, (title, b, n, lb, ln) in zip(axes, panels):
        keys = [("ap", "AP"), ("top3_hit", "Top-3 hit"), ("r10", "Recall in top 10%")]
        x = np.arange(len(keys))
        vb = [100 * b[k] if b[k] <= 1 else b[k] for k, _ in keys]
        vn = [100 * n[k] if n[k] <= 1 else n[k] for k, _ in keys]
        ax.bar(x - 0.2, vb, 0.38, color=C["base"], label=lb)
        ax.bar(x + 0.2, vn, 0.38, color=C["mc"], label=ln)
        for xi, a, c in zip(x, vb, vn):
            ax.text(xi - 0.2, a + 1, f"{a:.0f}", ha="center", fontsize=8, color=INK)
            ax.text(xi + 0.2, c + 1, f"{c:.0f}", ha="center", fontsize=8, color=INK)
        ax.set_xticks(x); ax.set_xticklabels([l for _, l in keys])
        ax.set_title(title, fontsize=10, color=INK); ax.set_ylim(0, 105)
        ax.legend(frameon=False, fontsize=8, loc="upper left")
        _style(ax)
    axes[0].set_ylabel("% (locked check half, 67 images)")
    fig.suptitle("Error maps without model files: where the wrong pixels are (lamella, Fred's check half)", fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(FIG / "error_maps_lamella.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    synapsenet(); mitoem(); lamella(); lamella_curve(); error_maps()
    print(sorted(p.name for p in FIG.glob("*.png")))
