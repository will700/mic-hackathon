# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "matplotlib", "pandas", "scipy", "scikit-image", "tifffile"]
# ///
"""Fred's visual loop: one material per round. Shows the masks (given models) with the most wrong pixels for a confusion
(e.g. lamella 2 against background 0) on LOOK images, with the image, the error and what the label-free maps say.
usage: uv run visual.py ROUND TRUE_CLASS PRED_CLASS [N]    Uses only folds 0-2 (the 'look' half); folds 3-4 test the idea.
"""
import os, sys
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from build_tables import lamella_case, FOLD  # noqa
import techniques as T  # noqa

rnd, tc, pc = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); N = int(sys.argv[4]) if len(sys.argv) > 4 else 6
rows = []
for i in sorted(FOLD):
    if FOLD[i] > 2: continue
    img, masks, truth, *_ = lamella_case(i)
    for m in masks:
        if m["recipe"] != "given": continue
        bad = (truth == tc) & (m["m"] == pc) | (truth == pc) & (m["m"] == tc)
        rows.append((bad.sum(), i, m["mask_id"]))
rows.sort(reverse=True)
pick, seen = [], set()
for n, i, mid in rows:
    if i in seen: continue
    seen.add(i); pick.append((n, i, mid))
    if len(pick) == N: break
fig, ax = plt.subplots(N, 4, figsize=(16, 2.9 * N))
cmap = matplotlib.colors.ListedColormap(["#333", "#e6b800", "#3a9", "#d33", "#88c"])
for r, (n, i, mid) in enumerate(pick):
    img, masks, truth, *_ = lamella_case(i)
    m = next(x for x in masks if x["mask_id"] == mid)["m"]
    ctx = T.features(img, (1, 1))
    bad = (truth == tc) & (m == pc) | (truth == pc) & (m == tc)
    oth = [x["m"] for x in masks if x["mask_id"] != mid and x["recipe"] == "given"]
    dis = np.mean([o != m for o in oth], 0)
    ax[r, 0].imshow(img, cmap="gray"); ax[r, 0].set_title(f"{i} image")
    ax[r, 1].imshow(m, cmap=cmap, vmin=0, vmax=4, interpolation="nearest"); ax[r, 1].set_title(f"{mid.split('/')[1]} mask")
    ax[r, 2].imshow(img, cmap="gray"); ax[r, 2].imshow(np.ma.masked_where(~bad, bad), cmap="autumn", alpha=.8)
    ax[r, 2].set_title(f"wrong {tc}<->{pc}: {n} px ({100 * n / m.size:.1f}%)")
    ax[r, 3].imshow(dis, cmap="magma"); ax[r, 3].contour(ctx["dark"], [0.5], colors="c", linewidths=.4)
    ax[r, 3].set_title(f"disagreement (2 others) ; cyan = dark; caught {100 * (bad & (dis > 0)).sum() / max(n, 1):.0f}%")
    for a in ax[r]: a.axis("off")
plt.tight_layout(); out = os.path.join(HERE, f"round{rnd}_{tc}_{pc}.png"); plt.savefig(out, dpi=55); print(out)
for n, i, mid in pick: print(i, mid, n)
