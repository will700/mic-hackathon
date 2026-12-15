"""Gallery of the models' biggest mistakes, 3 per material, dev images only.

Run:  python failure_gallery.py      (about a minute; needs per_class.csv from per_class.py)

Each row: the picture, the model's mask, the proofread mask, and where they disagree about that one material
(red = only the model says it is this material, blue = only the proofread mask does).
Rows are the lowest Dice for the material, one per milling sequence within a material, no image twice. The vacuum rows are fixed: img_0155 and img_0097
(the two most shaded images) and img_0162 (Fred's). Cracks need 300+ pixels in one of the masks, or there is nothing to see.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from scipy import ndimage as ndi
from per_class import DEV, HERE, NAMES, key, read, rows

COLOURS = ["#8c8c8c", "#e69f00", "#56b4e9", "#d81b60", "#1b1b4b"]
FIXED = {"vacuum": ["img_0155", "img_0097", "img_0162"]}
NUMBER = {v: k for k, v in NAMES.items()}

t = pd.read_csv(HERE / "per_class.csv").dropna(subset=["dice"])
assert set(t["image"]) <= set(DEV)
chosen, used = [], set(FIXED["vacuum"])                # no image appears twice
for material in ["Pt", "lamella", "cracks", "vacuum"]:
    d = t[(t["material"] == material) & (t[["truth_px", "model_px"]].max(axis=1) >= 300)].sort_values("dice")
    if material in FIXED:
        d = d[d["image"].isin(FIXED[material])].drop_duplicates("image")
    else:
        d = d[~d["image"].isin(used)]
    chosen += d.drop_duplicates("sequence").head(3).to_dict("records")
    used |= {c["image"] for c in chosen}

listing = []
for page in (1, 2, 3, 4):                               # one page per material
    part = chosen[(page - 1) * 3:page * 3]
    fig, axes = plt.subplots(3, 4, figsize=(16, 9.5) if page == 1 else (16, 12) if page == 3 else (12, 17))
    for r, c in zip(axes, part):
        slot = {key[c["image"]][s]: s for s in "ABCD"}
        a = read(rows[c["image"]]["image"]).astype(float)
        model, proof = (read(rows[c["image"]][f"label_{slot[w]}"]) for w in (c["model"], "proofread"))
        k = NUMBER[c["material"]]
        only_model, only_proof = (model == k) & (proof != k), (proof == k) & (model != k)
        # Zoom: the lamella area, plus anything that differs
        area = ndi.binary_opening((model > 0) | (proof > 0), iterations=3) | ndi.binary_opening(only_model | only_proof)
        if k in (1, 3):                                 # small things: zoom in on just them
            area = ndi.binary_opening((model == k) | (proof == k))
        pad = 130 if k == 3 else 45
        ys, xs = np.nonzero(area)
        y0, y1 = max(0, ys.min() - pad), min(a.shape[0], ys.max() + pad)
        x0, x1 = max(0, xs.min() - pad), min(a.shape[1], xs.max() + pad)
        box = np.s_[y0:y1, x0:x1]
        grey = dict(cmap="gray", vmin=np.percentile(a, 1), vmax=np.percentile(a, 99))
        for ax in r:
            ax.imshow(a[box], **grey)
            ax.axis("off")
        for ax, m in zip(r[1:3], (model, proof)):
            ax.imshow(m[box], cmap=ListedColormap(COLOURS), vmin=0, vmax=4, alpha=.5, interpolation="nearest")
        for m, colour in ((only_model, "#ff2020"), (only_proof, "#2090ff")):
            r[3].imshow(np.ma.masked_equal(m[box], False), cmap=ListedColormap([colour]), alpha=.75, interpolation="nearest")
        r[0].set_title(f"{c['image']}   {c['model']}   {c['material']}\nDice {c['dice']:.2f}", loc="left", fontweight="bold", fontsize=12)
        for ax, s in zip(r[1:], (c["model"], "proofread", "red = model only\nblue = proofread only")):
            ax.set_title(s, fontsize=11)
        said = {NAMES[j]: round(float((proof[only_model] == j).mean()), 2) for j in range(5) if only_model.any() and (proof[only_model] == j).mean() > .1}
        lost = {NAMES[j]: round(float((model[only_proof] == j).mean()), 2) for j in range(5) if only_proof.any() and (model[only_proof] == j).mean() > .1}
        print(f"{c['image']} {c['model']} {c['material']:8} Dice {c['dice']:.3f} {c['sequence']}  model only {only_model.sum():6} px (proofread says {said}), "
              f"proofread only {only_proof.sum():6} px (model says {lost})")
        listing.append(dict(page=page, image=c["image"], model=c["model"], material=c["material"], dice=c["dice"], sequence=c["sequence"],
                            model_only_px=int(only_model.sum()), proofread_only_px=int(only_proof.sum())))
    fig.legend(handles=[Patch(color=c, alpha=.6, label=NAMES[n]) for n, c in enumerate(COLOURS)], ncol=5, loc="lower center", fontsize=12)
    fig.tight_layout(rect=(0, .02, 1, 1))
    fig.savefig(HERE / f"failure_gallery_{page}_{part[0]['material']}.png", dpi=100)
    plt.close(fig)
pd.DataFrame(listing).to_csv(HERE / "failure_gallery.csv", index=False, float_format="%.4f")
