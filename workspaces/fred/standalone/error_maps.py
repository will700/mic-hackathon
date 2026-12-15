"""Error map for one mask: mark the parts of its borders that do not sit on a real edge in the picture (Fred's idea).

Run:  python error_maps.py edge        all 132 dev images; saves the tables and example pictures
      python error_maps.py step        the same with the second way of measuring an edge
      python error_maps.py step 20     a quick try on 20 dev images, each from a different milling sequence

How it works, for ONE mask (no other mask and no answer needed):
  1. Trace the border of each material and cut it into stretches of about 30 pixels.
  2. Measure how strong the picture's edges are along each stretch. Two ways:
       edge   average edge strength (as in workspaces/will/per-class: Gaussian 1 px + Sobel). Grain in the picture counts as edges
       step   brightness 2 to 5 px on one side minus the other side, averaged along the stretch first, so grain cancels out
  3. Divide by the median of all stretches of the same mask. Flag a stretch if it falls below a cut-off, such as half.
Checked afterwards against the proofread mask:
  misplaced   more than half of the stretch is over 5 px from the proofread border of that material (a really wrong border)
  any error   some wrong pixel lies within 5 px of the stretch (easy to meet, as most borders wobble by a pixel or two)
  recall      share of wrong pixels within 5 px of a flagged stretch. "Deep" wrong pixels are over 5 px from the proofread border
"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy import ndimage as ndi
from scipy.stats import rankdata
from skimage.measure import find_contours

from per_class import DEV, HERE, MODELS, NAMES, SEQ, key, read, rows

LENGTHS = [20, 30, 40]
CUTS = [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
MATERIALS = [1, 2, 3, 4]
NEAR = 5
METHOD = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ("edge", "step") else "edge"


def set_method(m):
    global METHOD
    METHOD = m


def load(i):
    slot = {key[i][s]: s for s in "ABCD"}
    masks = {w: read(rows[i][f"label_{s}"]).astype(np.uint8) for w, s in slot.items()}
    a = read(rows[i]["image"]).astype(np.float32)
    lo, hi = np.percentile(a, [1, 99])
    img = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
    smooth = ndi.gaussian_filter(img, 1.0)
    return img, smooth if METHOD == "step" else np.hypot(ndi.sobel(smooth, 0), ndi.sobel(smooth, 1)), masks


def step_along(smooth, line):
    """Brightness on one side of the border minus the other side, at every point of the line."""
    closed = np.allclose(line[0], line[-1])
    along = ndi.gaussian_filter1d(np.gradient(line, axis=0), 3, axis=0, mode="wrap" if closed else "nearest")
    across = np.c_[-along[:, 1], along[:, 0]] / (np.hypot(*along.T)[:, None] + 1e-9)
    side = lambda sign: np.mean([ndi.map_coordinates(smooth, (line + sign * d * across).T, order=1, mode="nearest") for d in (2, 3, 4, 5)], axis=0)
    return side(1) - side(-1)


def stretches(mask, g, length):
    """All border stretches of one mask: (material, points, edge strength divided by the mask's median stretch)."""
    out = []
    for k in MATERIALS:
        for line in find_contours((mask == k).astype(np.float32), 0.5):
            steps = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]
            pieces = max(1, round(steps[-1] / length))
            if steps[-1] < 10:                          # a speck; too short to judge
                continue
            part = np.minimum((steps / steps[-1] * pieces).astype(int), pieces - 1)
            strength = step_along(g, line) if METHOD == "step" else ndi.map_coordinates(g, line.T, order=1)
            out += [(k, line[part == p], abs(strength[part == p].mean())) for p in range(pieces) if (part == p).any()]
    middle = np.median([s for _, _, s in out])
    return [(k, pts, s / middle) for k, pts, s in out]


def grow(m):
    return ndi.maximum_filter(m, 2 * NEAR + 1)


def one_image(i):
    img, g, masks = load(i)
    truth = masks["proofread"]
    far = {}
    for k in MATERIALS:
        t = truth == k
        edge = t ^ ndi.binary_erosion(t, border_value=1)
        far[k] = ndi.distance_transform_edt(~edge) if edge.any() else np.full(t.shape, 1e3)
    table, pixels = [], []
    for who, mask in masks.items():
        wrong = {k: (mask == k) != (truth == k) for k in MATERIALS}
        near_wrong = {k: grow(wrong[k]) for k in MATERIALS}
        for length in LENGTHS:
            strength = {k: np.full(mask.shape, np.inf, np.float32) for k in MATERIALS}
            for k, pts, s in stretches(mask, g, length):
                y, x = np.round(pts).astype(int).T
                strength[k][y, x] = np.minimum(strength[k][y, x], s)
                table.append((i, SEQ[i], who, NAMES[k], length, s, len(pts), (far[k][y, x] > NEAR).mean() > 0.5, near_wrong[k][y, x].any()))
            if who == "proofread":
                continue
            for k in MATERIALS:
                w = np.nonzero(wrong[k])
                if not len(w[0]):
                    continue
                best = -ndi.maximum_filter(-strength[k], 2 * NEAR + 1)[w]   # weakest stretch within 5 px of each wrong pixel
                deep = far[k][w] > NEAR
                row = dict(image=i, sequence=SEQ[i], model=who, material=NAMES[k], length=length, wrong=len(best), deep=int(deep.sum()),
                           wrong_near_border=int(np.isfinite(best).sum()), deep_near_border=int(np.isfinite(best[deep]).sum()))
                for c in CUTS:
                    row[f"wrong_{c}"], row[f"deep_{c}"] = int((best < c).sum()), int((best[deep] < c).sum())
                pixels.append(row)
    return table, pixels


def auc(strength, bad):
    r = rankdata(strength)
    n, b = (~bad).sum(), bad.sum()
    return (r[~bad].sum() - n * (n + 1) / 2) / (n * b) if n and b else np.nan


def figure(i, who, length, cut, name):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    img, g, masks = load(i)
    mask, truth = masks[who], masks["proofread"]
    lines = stretches(mask, g, length)
    inner = ndi.binary_opening((truth > 0) | (mask > 0), iterations=3)
    ys, xs = np.nonzero(inner)
    y0, y1, x0, x1 = max(0, ys.min() - 25), min(img.shape[0], ys.max() + 25), max(0, xs.min() - 90), min(img.shape[1], xs.max() + 90)
    fig, axes = plt.subplots(1, 3, figsize=(16, 16 / 3 * (y1 - y0) / (x1 - x0) + 1.5))
    wrong = mask != truth
    for ax, title in zip(axes, ("The image", "Our check: weak borders in red", "Where the mask is really wrong")):
        ax.imshow(img, cmap="gray")
        ax.set(xlim=(x0, x1), ylim=(y1, y0))
        ax.set_title(title, fontsize=19, pad=10)
        ax.axis("off")
    axes[2].imshow(np.ma.masked_equal(wrong, False), cmap=matplotlib.colors.ListedColormap(["#ffb000"]), alpha=.8, interpolation="nearest")
    for ax in axes[1:]:
        for k, pts, s in lines:
            if s >= cut:
                ax.plot(pts[:, 1], pts[:, 0], color="#58d3ff", lw=1.6)
        for k, pts, s in lines:
            if s < cut:
                ax.plot(pts[:, 1], pts[:, 0], color="#ff2d2d", lw=5, solid_capstyle="round")
    fig.legend(handles=[Line2D([], [], color="#58d3ff", lw=3, label="border on a real edge"), Line2D([], [], color="#ff2d2d", lw=6, label="border on a weak edge"),
                        Patch(color="#ffb000", label="wrong pixels (answer key)")], ncol=3, loc="lower center", fontsize=16, frameon=False)
    fig.text(0.01, 0.015, f"{i}, {who}", fontsize=12, color="grey")
    fig.tight_layout(rect=(0, .06, 1, 1))
    fig.savefig(HERE / name, dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    images = DEV
    if len(sys.argv) > 2:
        shown = ["img_0155"] + [str(i) for i in np.random.default_rng(1).permutation(DEV)]
        images = list({SEQ[i]: i for i in shown[::-1]}.values())[::-1][:int(sys.argv[2])]
    start = time.time()
    with ProcessPoolExecutor(3, initializer=set_method, initargs=(METHOD,)) as pool:
        done = list(pool.map(one_image, images))
    used = time.time() - start
    print(f"{len(images)} images, {len({SEQ[i] for i in images})} sequences: {used:.0f} s, so all 132 would take about {used / len(images) * 132 / 60:.1f} minutes")
    t = pd.DataFrame([r for a, _ in done for r in a], columns=["image", "sequence", "mask", "material", "length", "strength", "points", "misplaced", "any_error"])
    p = pd.DataFrame([r for _, b in done for r in b])
    model, proof = t[t["mask"] != "proofread"], t[t["mask"] == "proofread"]
    seqs = np.array(sorted(t["sequence"].unique()))
    rng = np.random.default_rng(0)
    draws = rng.multinomial(len(seqs), np.ones(len(seqs)) / len(seqs), size=2000)

    def interval(top, bottom, s):
        """95% interval for sum(top) / sum(bottom), re-drawing milling sequences."""
        a = pd.DataFrame(dict(a=np.asarray(top, float), b=np.asarray(bottom, float), s=np.asarray(s))).groupby("s").sum().reindex(seqs, fill_value=0).to_numpy()
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.nanpercentile((draws @ a[:, 0]) / (draws @ a[:, 1]), [2.5, 97.5])

    out = []
    for length in LENGTHS:
        for k in ["all"] + [NAMES[m] for m in MATERIALS]:
            m, q, w = (d[(d["length"] == length) & ((d["material"] == k) | (k == "all"))] for d in (model, proof, p))
            for c in CUTS:
                f = m["strength"] < c
                lo, hi = interval(m["misplaced"] & f, f, m["sequence"])
                rlo, rhi = interval(w[f"deep_{c}"], w["deep"], w["sequence"])
                hit = (m["misplaced"] & f).sum()
                prec, found = hit / max(f.sum(), 1), hit / max(m["misplaced"].sum(), 1)
                out.append(dict(length=length, material=k, cut=c, stretches=len(m), flagged=f.mean(), proofread_flagged=(q["strength"] < c).mean(),
                                flagged_misplaced=prec, lo=lo, hi=hi, all_misplaced=m["misplaced"].mean(), flagged_any_error=(m["any_error"] & f).sum() / max(f.sum(), 1),
                                all_any_error=m["any_error"].mean(), misplaced_found=found, f1=2 * prec * found / max(prec + found, 1e-9), auc=auc(m["strength"], m["misplaced"].to_numpy()),
                                wrong_px_found=w[f"wrong_{c}"].sum() / w["wrong"].sum(), wrong_px_possible=w["wrong_near_border"].sum() / w["wrong"].sum(),
                                deep_px_found=w[f"deep_{c}"].sum() / max(w["deep"].sum(), 1), deep_lo=rlo, deep_hi=rhi, deep_px_possible=w["deep_near_border"].sum() / max(w["deep"].sum(), 1)))
    out = pd.DataFrame(out)
    pd.set_option("display.width", 300)
    show = lambda d: print(d.to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    print("\nAll cut-offs, 30 px, all materials"); show(out[(out.length == 30) & (out.material == "all")])
    print("\nFixed rule (below half the median), by material"); show(out[(out.length == 30) & (out.cut == 0.5)])
    print("\nStretch length, below half"); show(out[(out.material == "all") & (out.cut == 0.5)])

    # Fair test: pick length and cut-off (best F1 for misplaced stretches) on 4 groups of sequences, score on the 5th
    from per_class import split
    fold = {i: int(f[-1]) for f, ids in split["dev_folds"].items() for i in ids}
    for k in ["all"] + [NAMES[m] for m in MATERIALS]:
        d = model[(model.material == k) | (k == "all")]
        fo = d["image"].map(fold)
        options = [(n, c) for n in LENGTHS for c in CUTS]
        count = {(n, c, f): (lambda x: (int((x.misplaced & (x.strength < c)).sum()), int((x.strength < c).sum()), int(x.misplaced.sum()), len(x)))(d[(d.length == n) & (fo == f)]) for n, c in options for f in range(5)}
        tot, chosen = np.zeros(4), []
        for f in range(5):
            def f1(o):
                a = sum(np.array(count[(*o, h)]) for h in range(5) if h != f)
                return 2 * a[0] / max(a[1] + a[2], 1)
            best = max(options, key=f1)
            chosen.append(best)
            tot += count[(*best, f)]
        print(f"fair test, {k:8}: {tot[0] / max(tot[1], 1):.0%} of flagged stretches misplaced (all stretches {tot[2] / tot[3]:.1%}), finds {tot[0] / max(tot[2], 1):.0%} of misplaced ones, flags {tot[1] / tot[3]:.1%}; chosen {chosen}")
    by = model[(model.length == 30)].groupby("mask").apply(lambda d: pd.Series(dict(misplaced=d.misplaced.mean(), flagged=(d.strength < .5).mean(), right=(d.misplaced & (d.strength < .5)).sum() / max((d.strength < .5).sum(), 1), auc=auc(d.strength, d.misplaced.to_numpy()))), include_groups=False)
    print("\nBy model, 30 px, below half\n", by.round(3).to_string())
    print(f"\n{len(LENGTHS) * len(CUTS)} versions (length x cut-off) of the {METHOD} method")
    if len(sys.argv) < 3:
        out.to_csv(HERE / f"error_maps_{METHOD}.csv", index=False, float_format="%.4f")
        t[t.length == 30].drop(columns="length").to_csv(HERE / f"error_maps_stretches_{METHOD}.csv", index=False, float_format="%.4g")
    for n, (i, w) in enumerate([("img_0155", "model_3"), ("img_0097", "model_3"), ("img_0162", "model_3")], 1):
        figure(i, w, *((40, 0.3) if METHOD == "step" else (40, 0.5)), f"error_map_{METHOD}_{n}_{i}.png")    # the settings the fair test chose
