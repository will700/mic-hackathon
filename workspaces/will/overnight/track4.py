# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-image", "tifffile", "imagecodecs"]
# ///
"""Track 4 with the recommended judge itself (judge/overnight_judge.py, one mask at a time):
 1. Image changes (noise, blur, low contrast, brighter): does the judge's quality for the same mask barely move? Rank correlation with
    the original and mean change.
 2. A good-looking mask in the wrong place (shifted by 8% of the width; or a mask from another image of the same object): is it flagged?
    AUROC: original masks against moved ones.
Lamella: 30 dev images (fixed choice), the 3 given model masks, full resolution from data/fibsem. Vesicles: 4 loop volumes x 4 of our masks (3D is slow)."""
import csv, json, os, sys
import numpy as np, pandas as pd, tifffile, scipy.ndimage as ndi
from scipy.stats import spearmanr
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path.insert(0, os.path.join(HERE, "judge")); sys.path.insert(0, HERE)
from overnight_judge import overnight_judge  # noqa
sys.path.insert(0, os.path.join(HERE, "design")); from compare import auroc  # noqa

def changes(img, rng):
    a = img.astype(np.float32); lo, hi = np.percentile(a, [1, 99]); s = hi - lo
    return {"noise": a + rng.normal(0, 0.08 * s, a.shape), "blur": ndi.gaussian_filter(a, 1.5), "low contrast": (a - a.mean()) * 0.5 + a.mean(),
            "brighter": a + 0.2 * s}

def moved(m, other):
    sh = [0] * m.ndim; sh[-1] = int(0.08 * m.shape[-1])
    return {"shifted": np.roll(m, sh, axis=tuple(range(m.ndim))), "another image": other}

def q(img, m, obj): return overnight_judge(img, [m], obj)["masks"][0]["quality"]

rows = []; rng = np.random.default_rng(0)
# lamella
D = os.path.join(REPO, "data/fibsem"); split = json.load(open(os.path.join(REPO, "shared/splits/lamella_split.json")))
dev = sorted(split["dev"]); pick = [dev[i] for i in np.random.default_rng(1).choice(len(dev), 30, replace=False)]
data = {r["image_id"]: r for r in csv.DictReader(open(f"{D}/data.csv"))}; key = {r["image_id"]: r for r in csv.DictReader(open(f"{D}/key.csv"))}
def lam(i):
    r = data[i]; img = tifffile.imread(f"{D}/{r['image']}"); img = img[..., 0] if img.ndim == 3 else img
    ms = [tifffile.imread(f"{D}/{r['label_' + s]}") for s in "ABCD" if key[i][s] != "proofread"]
    return img, [m[..., 0] if m.ndim == 3 else m for m in ms]
for k, i in enumerate(pick):
    img, ms = lam(i); _, ms2 = lam(pick[(k + 1) % len(pick)])
    ch = changes(img, rng)
    for j, m in enumerate(ms):
        base = q(img, m, "lamella"); row = dict(dataset="lamella", case=i, mask=j, original=base)
        for n, im2 in ch.items(): row[n] = q(im2, m, "lamella")
        other = ms2[j] if ms2[j].shape == m.shape else np.roll(m, m.shape[0] // 3, 0)
        for n, m2 in moved(m, other).items(): row[n] = q(img, m2, "lamella")
        rows.append(row)
    print("lamella", k, flush=True)
# vesicles: 8 loop volumes
import build_tables as B
cs = sorted(c for c, v in B.T1.items() if v["dataset"] == "ves" and v["part"] == "loop")[:4]  # 3D is slow: 4 volumes x 4 masks
for k, c in enumerate(cs):
    img, masks, *_ = B.vol_case(c); _, masks2, *_ = B.vol_case(cs[(k + 1) % len(cs)])
    ch = changes(img, rng)
    for j, mk in enumerate(masks):
        if mk["recipe"] not in ("u2d_s0", "u2d_short", "u3d_s0", "u3d_few"): continue
        m = mk["m"]; base = q(img, m, "vesicle"); row = dict(dataset="vesicle", case=c, mask=j, original=base)
        for n, im2 in ch.items(): row[n] = q(im2, m, "vesicle")
        o = masks2[j]["m"] if j < len(masks2) else m
        if o.shape != m.shape:
            o2 = np.zeros_like(m); s_ = tuple(slice(0, min(a, b)) for a, b in zip(m.shape, o.shape)); o2[s_] = o[s_]; o = o2
        for n, m2 in moved(m, o).items(): row[n] = q(img, m2, "vesicle")
        rows.append(row)
    print("vesicle", k, flush=True)
r = pd.DataFrame(rows); r.to_csv(os.path.join(HERE, "design/out/track4_rows.csv"), index=False)
out = []
for ds, g in r.groupby("dataset"):
    for n in ("noise", "blur", "low contrast", "brighter"):
        out.append(dict(dataset=ds, test=n, rank_corr_with_original=spearmanr(g.original, g[n]).statistic, mean_abs_change=(g[n] - g.original).abs().mean()))
    for n in ("shifted", "another image"):
        out.append(dict(dataset=ds, test=n, flagged_AUROC=auroc(np.r_[g.original, g[n]], np.r_[np.zeros(len(g)), np.ones(len(g))].astype(bool)),
                        mean_quality_original=g.original.mean(), mean_quality_moved=g[n].mean()))
print(pd.DataFrame(out).round(3).to_string(index=False))
