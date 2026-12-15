"""Picture of model_3's big vacuum mistakes, plus a fair test of 'is vacuum worse where it is shaded?'
Run:  python vacuum_failures.py <shade.csv>"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from scipy.stats import spearmanr
from per_class import HERE, NAMES, key, read, rows

colours = ["#8c8c8c", "#e69f00", "#56b4e9", "#d81b60", "#1b1b4b"]
show = ["img_0155", "img_0162", "img_0097", "img_0034"]
fig, axes = plt.subplots(len(show), 4, figsize=(16, 2.75 * len(show)))
for r, i in zip(axes, show):
    slot = {key[i][s]: s for s in "ABCD"}
    a = read(rows[i]["image"])[::2, ::2]
    good, bad = (read(rows[i][f"label_{slot[w]}"])[::2, ::2] for w in ("proofread", "model_3"))
    r[0].imshow(a, cmap="gray", vmin=np.percentile(a, 1), vmax=np.percentile(a, 99))
    for ax, m in zip(r[1:3], (good, bad)):
        ax.imshow(m, cmap=ListedColormap(colours), vmin=0, vmax=4, interpolation="nearest")
    r[3].imshow(a, cmap="gray", vmin=np.percentile(a, 1), vmax=np.percentile(a, 99))
    r[3].imshow(np.ma.masked_equal((good == 4) != (bad == 4), False), cmap=ListedColormap(["#ff2d2d"]), alpha=.6)
    for ax, s in zip(r, (i, "proofread", "model_3", "vacuum mistakes in red")):
        ax.set_title(s); ax.axis("off")
    w = (good == 4) != (bad == 4)
    n, c = np.unique(good[w] * 10 + bad[w], return_counts=True)
    print(i, [(NAMES[x // 10], "->", NAMES[x % 10], round(y / w.sum(), 2)) for x, y in zip(n, c) if y > .05 * w.sum()],
          "| wrong px grey", round(float(a[w].mean()), 1), "true vacuum grey", round(float(a[good == 4].mean()), 1), "lamella", round(float(a[good == 2].mean()), 1))
fig.legend(handles=[Patch(color=c, label=NAMES[k]) for k, c in enumerate(colours)], ncol=5, loc="lower center")
fig.tight_layout(rect=(0, .03, 1, 1))
fig.savefig(HERE / "vacuum_failures.png", dpi=90)

t = pd.read_csv(HERE / "per_class.csv")
v = t[t.material == "vacuum"].pivot(index="image", columns="model", values="dice")
seq = t.groupby("image")["sequence"].first()
s = pd.read_csv(sys.argv[1]).set_index("image")["vac_shade"].reindex(v.index)
groups, rng = [np.flatnonzero(seq == q) for q in seq.unique()], np.random.default_rng(0)
for m in v:
    b = [spearmanr(s.iloc[p], v[m].iloc[p]).statistic for p in (np.concatenate([groups[g] for g in rng.integers(0, len(groups), len(groups))]) for _ in range(2000))]
    print(m, "shade vs vacuum Dice", round(spearmanr(s, v[m]).statistic, 2), "95% interval", np.percentile(b, [2.5, 97.5]).round(2))
low = v["model_3"] < .9
print("model_3 vacuum Dice below 0.9:", {i: seq[i] for i in v.index[low]}, "of which shaded over 0.05:", int((s[low] > .05).sum()))
