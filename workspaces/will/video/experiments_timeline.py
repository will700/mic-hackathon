# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib", "numpy"]
# ///
"""A frame for the video: every experiment in the team's log as one dot on a 3-day timeline, kept in blue, dropped in orange (on the video page: kept in OURS, dropped in OTHER, shared/video/frame.md).

usage: uv run experiments_timeline.py [--bg white|page]   -> data/_work/video/experiments_timeline[_white|_page].png (1920x1080)
Reads shared/explorer/web/results/experiments.json (the Results tab's log). 'info' and 'started' entries are drawn small and grey.
"""
import json, os, sys, datetime as dt
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../.."))
E = json.load(open(f"{REPO}/shared/explorer/web/results/experiments.json"))["experiments"]
MODE = sys.argv[sys.argv.index("--bg") + 1] if "--bg" in sys.argv else "dark"; WHITE = MODE in ("white", "page")
KEPT, DROP = "#338ced", "#e76624"
if MODE == "page": BG, INK, INK2, GRID, OTHER = "#f7f5ef", "#1a1a18", "#525252", "#dcd7c9", "#d9d3c4"; KEPT, DROP = "#3b5029", "#b5aa8f"
elif WHITE: BG, INK, INK2, GRID, OTHER = "#ffffff", "#1f1f1f", "#6b6b6b", "#dcdcdc", "#b8bcc4"
else: BG, INK, INK2, GRID, OTHER = "#0a0c10", "#efefef", "#9c9c9c", "#2a2e36", "#4a4f5a"
t0 = dt.datetime(2026, 12, 15, 0, 0)
hours = lambda x: (dt.datetime.fromisoformat(f"{x['date']}T{x['time']}") - t0).total_seconds() / 3600
rows = {"kept": 1.0, "dropped": 0.0}
rng = np.random.default_rng(7)

fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=BG); ax = fig.add_axes([0.2, 0.2, 0.75, 0.55], facecolor=BG)
for k, (s, col, size) in enumerate((("other", OTHER, 40), ("kept", KEPT, 120), ("dropped", DROP, 120))):
    xs = [x for x in E if (x["status"] if x["status"] in rows else "other") == s]
    h = np.array([hours(x) for x in xs]); y = np.full(len(h), rows.get(s, 0.5)) + rng.uniform(-0.17, 0.17, len(h))
    ax.scatter(h, y, s=size, color=col, edgecolors=BG, linewidths=1.5, zorder=3 if s != "other" else 2)
n = {s: sum(x["status"] == s for x in E) for s in ("kept", "dropped")}
tr = matplotlib.transforms.blended_transform_factory(ax.transAxes, ax.transData)
ax.text(-0.03, 1.0, f"{n['kept']} kept", color=INK, fontsize=28, ha="right", va="center", transform=tr)
ax.text(-0.03, 0.0, f"{n['dropped']} dropped", color=INK, fontsize=28, ha="right", va="center", transform=tr)
ax.text(-0.03, 0.5, "notes", color=INK2, fontsize=20, ha="right", va="center", transform=tr)
for d in range(4):
    ax.axvline(24 * d, color=GRID, lw=1, zorder=1)
for d, lab in enumerate(("15 Dec", "16 Dec", "17 Dec")):
    ax.text(max(24 * d + 12, 14), -0.55, lab, color=INK2, fontsize=22, ha="center")
ax.set_xlim(7, 62); ax.set_ylim(-0.7, 1.35); ax.axis("off")
fig.text(0.2, 0.86, f"{len(E)} experiments in three days", color=INK, fontsize=46, weight="bold")
fig.text(0.2, 0.80, "every one logged, with what it showed and where the evidence is", color=INK2, fontsize=24)
out = f"{REPO}/data/_work/video/experiments_timeline{'_' + MODE if WHITE else ''}.png"; fig.savefig(out, facecolor=BG); print(out)
