# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "joblib"]
# ///
"""Fred's request (workspaces/fred/request-for-will-per-class.md), full resolution, all 132 dev lamella images.

Part 1: Dice of model_1..3 against the proofread mask, per material (1 Pt, 2 lamella, 3 cracks/holes, 4 vacuum).
Part 2: one-mask grades per material (each mask graded alone, no other mask, no key), with and without levelling:
  edges  mean |grad I| on the material's border, border widths 1, 3, 7 px
  fit    self-learned image fit: Gaussian per class on that mask's own labels, mean log posterior of the material
  phys   physics checks (lamella in one piece, Pt on one side, no vacuum inside the slab, cracks thin and inside)
  dimlam model_3's mistake: share of the mask's vacuum that looks like its lamella (pixels nearer lamella's grey)
Levelling: none | plane (first-order plane fitted to that material's pixels in that mask, subtracted) |
           flat (divide by a Gaussian blur with sigma = width / 8).
The key is read only in the scoring step (score()), never by a grade. Holdout images are never loaded.

Usage: uv run per_class.py [-j 32]   -> data/_work/per_class/grades.json, then summary tables to results.md
"""
import csv, json, sys, time
from pathlib import Path
import numpy as np, tifffile
from scipy import ndimage as ndi
from joblib import Parallel, delayed

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
LAM = ROOT / "data" / "fibsem"
OUT = ROOT / "data" / "_work" / "per_class"; OUT.mkdir(parents=True, exist_ok=True)
SPLIT = json.load(open(ROOT / "shared" / "splits" / "lamella_split.json"))
DEV = sorted(SPLIT["dev"])
SEQ = {i: c["cluster_id"] for c in SPLIT["clusters"] for i in c["ids"]}       # milling sequence
FOLD = {i: int(f.split("_")[1]) for f, ids in SPLIT["dev_folds"].items() for i in ids}
ROWS = {r["image_id"]: r for r in csv.DictReader(open(LAM / "data.csv"))}
MAT = {1: "Pt", 2: "lamella", 3: "cracks", 4: "vacuum"}
LEVELS = ("none", "plane", "flat")


def load(i):
    assert i in FOLD, "dev images only"
    r = ROWS[i]
    a = tifffile.imread(LAM / r["image"]); a = (a[..., 0] if a.ndim == 3 else a).astype(np.float32)
    lo, hi = np.percentile(a, [1, 99]); img = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
    labs = {s: tifffile.imread(LAM / r[f"label_{s}"]).astype(np.uint8) for s in "ABCD"}
    return img, labs


def level(img, lab, c, how):
    if how == "none": return img
    if how == "flat":
        return img / (ndi.gaussian_filter(img, img.shape[1] / 8) + 1e-3)
    ys, xs = np.nonzero(lab == c)
    if len(ys) < 50: return img
    k = np.random.default_rng(0).choice(len(ys), min(len(ys), 20000), replace=False)
    A = np.c_[ys[k], xs[k], np.ones(len(k))]
    coef, *_ = np.linalg.lstsq(A, img[ys[k], xs[k]], rcond=None)
    yy, xx = np.mgrid[:img.shape[0], :img.shape[1]]
    return img - (coef[0] * yy + coef[1] * xx + coef[2]) + img[ys, xs].mean()


def grad(img):
    g = ndi.gaussian_filter(img, 1.0)
    return np.hypot(ndi.sobel(g, 0), ndi.sobel(g, 1))


def border(lab, c, width):
    m = lab == c
    b = m ^ ndi.binary_erosion(m) | (ndi.binary_dilation(m) & ~m)
    return ndi.binary_dilation(b, iterations=(width - 1) // 2) if width > 1 else b


def feats(img):
    s3 = ndi.gaussian_filter(img, 3); s8 = ndi.gaussian_filter(img, 8)
    sd = np.sqrt(np.maximum(ndi.gaussian_filter(img ** 2, 3) - s3 ** 2, 0))
    return np.stack([img, s3, s8, np.log(sd + 1e-3)], -1)


def fit_scores(F, lab, rng):
    """Gaussian per class on this mask's own labels; mean log posterior of each material over its own pixels."""
    cls = [c for c in range(5) if (lab == c).sum() >= 50]
    mus, icov, logdet, prior = {}, {}, {}, {}
    for c in cls:
        idx = np.flatnonzero(lab.ravel() == c); idx = rng.choice(idx, min(len(idx), 5000), replace=False)
        X = F.reshape(-1, F.shape[-1])[idx]; mu = X.mean(0); C = np.cov(X.T) + 1e-4 * np.eye(X.shape[1])
        mus[c], icov[c], logdet[c], prior[c] = mu, np.linalg.inv(C), np.linalg.slogdet(C)[1], (lab == c).mean()
    out = {}
    for c in MAT:
        if c not in cls: out[c] = np.nan; continue
        idx = np.flatnonzero(lab.ravel() == c); idx = rng.choice(idx, min(len(idx), 20000), replace=False)
        X = F.reshape(-1, F.shape[-1])[idx]
        ll = np.stack([-0.5 * np.einsum("ni,ij,nj->n", X - mus[k], icov[k], X - mus[k]) - 0.5 * logdet[k]
                       + np.log(prior[k]) for k in cls], 1)
        lp = ll[:, cls.index(c)] - np.logaddexp.reduce(ll, 1)
        out[c] = float(lp.mean())
    return out


def physics(img, lab):
    """Higher = more plausible. One number per material."""
    lam = lab == 2; out = {}
    n = ndi.label(lam)[1]; sizes = ndi.sum(lam, ndi.label(lam)[0], range(1, n + 1)) if n else []
    out[2] = float(max(sizes) / lam.sum()) if n else np.nan                 # share of lamella in its largest piece
    slab = ndi.binary_fill_holes(lam | (lab == 3))
    vac = lab == 4
    out[4] = -float((vac & slab).sum() / max(slab.sum(), 1))                 # vacuum inside the slab
    cr = lab == 3
    if cr.sum():
        inside = (cr & ndi.binary_dilation(slab, iterations=3)).sum() / cr.sum()
        thick = ndi.distance_transform_edt(cr)[cr].mean()                    # mean half-thickness, px
        out[3] = float(inside - 0.05 * thick)
    else: out[3] = np.nan
    pt = lab == 1
    if pt.sum() and lam.sum():
        ys, xs = np.nonzero(lam); cy, cx = ys.mean(), xs.mean()
        py, px = np.nonzero(pt)
        # Pt should sit on one side of the lamella: angle spread of Pt pixels around the lamella centre (circular)
        ang = np.arctan2(py - cy, px - cx); R = np.hypot(np.cos(ang).mean(), np.sin(ang).mean())
        out[1] = float(R)
    else: out[1] = np.nan
    return out


def dimlam(img, lab):
    v, l = lab == 4, lab == 2
    if v.sum() < 50 or l.sum() < 50: return np.nan
    mv, ml = np.median(img[v]), np.median(img[l])
    g = ndi.gaussian_filter(img, 2)
    return -float((np.abs(g[v] - ml) < np.abs(g[v] - mv)).mean())


def grade_image(i):
    img, labs = load(i); rng = np.random.default_rng(int(i[4:]))
    G = {}
    flat = level(img, None, None, "flat")
    for s, lab in labs.items():
        g = {}
        for how in LEVELS:
            for c in MAT:
                im = flat if how == "flat" else level(img, lab, c, how)
                gm = grad(im)
                for w in (1, 3, 7):
                    b = border(lab, c, w)
                    g[f"edges_w{w}_{how}|{c}"] = float(gm[b].mean()) if b.sum() >= 20 else np.nan
            ims = {"none": img, "flat": flat}.get(how)
            if ims is None:   # plane: fit per material, so features per material
                for c in MAT:
                    g[f"fit_{how}|{c}"] = fit_scores(feats(level(img, lab, c, "plane")), lab, rng)[c]
            else:
                for c, v in fit_scores(feats(ims), lab, rng).items(): g[f"fit_{how}|{c}"] = v
        for c, v in physics(img, lab).items(): g[f"phys|{c}"] = v
        g["dimlam|4"] = dimlam(img, lab); g["dimlam|2"] = g["dimlam|4"]
        g["dimlam_flat|4"] = dimlam(flat, lab); g["dimlam_flat|2"] = g["dimlam_flat|4"]
        # Dice inputs (scoring only): per-material pixel counts kept as masks would be too big; store labels' hash-free stats
        G[s] = g
    # pairwise Dice between slots per material, for scoring later (no key used here)
    D = {}
    for a in "ABCD":
        for b in "ABCD":
            if a < b:
                for c in MAT:
                    x, y = labs[a] == c, labs[b] == c; t = x.sum() + y.sum()
                    D[f"{a}{b}|{c}"] = float(2 * (x & y).sum() / t) if t else np.nan
    return i, G, D


def main():
    j = int(sys.argv[sys.argv.index("-j") + 1]) if "-j" in sys.argv else 16
    t = time.time()
    res = Parallel(n_jobs=j, verbose=5)(delayed(grade_image)(i) for i in DEV)
    json.dump({i: dict(grades=G, dice=D) for i, G, D in res}, open(OUT / "grades.json", "w"))
    print(f"graded {len(res)} images in {time.time() - t:.0f} s -> {OUT / 'grades.json'}")


if __name__ == "__main__":
    main()
