# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "matplotlib", "pillow", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""Test queue item risk-coverage-curve: share accepted (coverage) against share bad among the accepted (risk), as Zenk 2025 plots it, for the judge's
Accept score, on the masks we were GIVEN (blue) and on masks from our OWN trained models (orange: real model mistakes, E22/E23). Dots: the shipped
balanced cut. Lamella: 3 masks, the first mask's agreement score (E23b cache, the judge as shipped at 14:25: given3 vs rand3). Vesicles, placenta: one mask, overlap with the @loop
reference (sealed volumes only; given: e22fix cache, own: E22 'one' draws). Bad lines: lamella as E23; 3D the leave-one-out line (given masks scored against the vote of the others; audit fix). Counted per mask (not per sequence).
usage (repo root): uv run workspaces/will/dayrun/e26/risk_coverage.py  -> shared/explorer/web/results/day_risk.webp, e26/report_risk.md"""
import glob, json, os, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402
CAL = json.load(open(os.path.join(HERE, "../reference/calibration_loop.json")))
PL = json.load(open(os.path.join(REPO, "workspaces/will/overnight/judge/params_lamella.json")))
BLUE, ORANGE, INK, INK2 = "#257de0", "#f47230", "#191919", "#666666"


def curve(score, bad):
    o = np.argsort(-np.asarray(score), kind="stable"); b = np.asarray(bad, float)[o]; n = np.arange(1, len(b) + 1)
    return n / len(b), np.cumsum(b) / n


Q = E.truth_table().set_index("mask_id"); panels = {}
# lamella
R = []
for f in glob.glob(f"{E.DW}/e23b/*.json"):
    d = json.load(open(f))
    for r in d["rows"]:
        if r["config"] in ("given3", "rand3"):
            t = r["ids"].index(r["top"]); R.append(dict(cfg=r["config"], s=r["quality"][t], acc=r["acc_top"]))
R = pd.DataFrame(R); line = PL["bad_below_accuracy"]
panels["Lamella, 3 masks (first mask)"] = {k: (g.s.values, (g.acc < line).values) for k, g in (("given", R[R.cfg == "given3"]), ("own", R[R.cfg == "rand3"]))} | {"cut": PL["accept_from"]["balanced"]}
# 3D one mask
G = json.load(open(f"{E.DW}/e22fix/given.json"))
for ds in ("vesicle", "placenta"):
    ln = E.fair_line(ds); LOO = E.loo_quality()   # audit fix: given masks judged by the vote of the others, line from the same
    gs, gb = [], []
    for c, v in G.items():
        if v["ds"] == ds and "ref" in v:
            for k, x in zip(v["ids"], v["ref"]): gs.append(x); gb.append(LOO[k] < ln)
    os_, ob = [], []
    for f in glob.glob(f"{E.DW}/e22/*.json"):
        d = json.load(open(f))
        if d["dataset"] != ds or d["part"] != "sealed": continue
        for r in d["rows"]:
            if r["config"] == "one": os_.append(r["scores"][0]); ob.append(Q.quality[r["top"]] < ln)
    panels[f"{ds.capitalize()}, one mask"] = {"given": (np.array(gs), np.array(gb)), "own": (np.array(os_), np.array(ob)), "cut": CAL[ds]["dice_cuts"]["balanced"]}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#cccccc", "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})
fig, axs = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True); lines = ["# Risk-coverage: share accepted against share bad among accepted", ""]
for ax, (title, P) in zip(axs, panels.items()):
    for k, col, lab in (("given", BLUE, "masks we were given"), ("own", ORANGE, "masks from our own models")):
        s, b = P[k]; x, y = curve(s, b); ax.plot(x, y, color=col, lw=2, label=lab)
        acc = s >= P["cut"]; cx, cy = acc.mean(), (b[acc].mean() if acc.any() else 0)
        ax.plot([cx], [cy], "o", ms=8, color=col, mec="white", mew=2, zorder=3)
        lines.append(f"- {title}, {lab}: {len(s)} masks, {b.mean():.0%} bad overall; at the shipped balanced cut {acc.mean():.0%} accepted, {cy:.0%} bad among them")
    ax.axhline(.10, color="#bbbbbb", lw=1, ls="--"); ax.text(1.0, .11, "promise: 10% bad", ha="right", va="bottom", color=INK2, fontsize=9)
    ax.set_title(title, color=INK, fontsize=11, loc="left"); ax.set_xlabel("share accepted"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.grid(color="#eeeeee", lw=.8); ax.spines[["top", "right"]].set_visible(False)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1)); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
axs[0].set_ylabel("bad among accepted"); axs[0].legend(frameon=False, loc="upper left", labelcolor=INK)
fig.tight_layout(); out = os.path.join(REPO, "shared/explorer/web/results/day_risk.webp"); fig.savefig(out.replace(".webp", ".png"), dpi=110)
from PIL import Image; Image.open(out.replace(".webp", ".png")).save(out, quality=88); os.remove(out.replace(".webp", ".png"))
lines += ["", "Dots: the shipped balanced cut. Lamella line: 99.56% of pixels right; 3D lines: the E12 vote-Dice lines. Per mask; few volumes (14 vesicle, 5 placenta sealed)."]
txt = "\n".join(lines); open(os.path.join(HERE, "report_risk.md"), "w").write(txt); print(txt)
