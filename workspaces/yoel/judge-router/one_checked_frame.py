# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy","scipy","tifffile","imagecodecs","scikit-learn"]
# ///
"""If a person checks ONE frame of a milling sequence, can we pick the technique, or the mask source, for its other frames?
Needs the csv files router.py writes. Run: uv run workspaces/yoel/judge-router/one_checked_frame.py"""
import csv
import numpy as np
import router as r
Q = np.arange(len(r.DEV)); rng = np.random.default_rng(0)
def ci(d, c):
    u = np.unique(c); p = np.array([d[c == k].mean() for k in u]); g = rng.integers(0, len(u), (4000, len(u)))
    return p.mean(), *np.quantile(p[g].mean(1), [.025, .975]), len(u)
def run(Y, cid, fold, names):
    """Expected score of 'use what did best on one other frame', averaged over every choice of that frame; ties -> training-fold mean."""
    w = np.array([1 / (cid == c).sum() for c in cid]); one, fix, far = [], [], []; keep = []
    for n in range(len(Y)):
        o = np.flatnonzero((cid == cid[n]) & (np.arange(len(Y)) != n))
        if not len(o): continue
        t = fold != fold[n]; prior = (Y[t] * w[t, None]).sum(0) / w[t].sum(); s = np.flatnonzero(t)
        pick = lambda idx: np.mean([Y[n, (Y[k] + 1e-3 * prior).argmax()] for k in idx])
        keep.append(n); one.append(pick(o)); far.append(pick(s)); fix.append(Y[n, prior.argmax()])
    one, fix, far, c = map(np.array, (one, fix, far, cid[keep]))
    for lab, v in (("fixed pick", fix), ("one checked frame, same sequence", one), ("one checked frame, other sequence", far)):
        print(f"    {lab:36s} {ci(v, c)[0]:.3f}")
    m, lo, hi, k = ci(one - fix, c); d = np.array([(one - fix)[c == j].mean() for j in np.unique(c)])
    print(f"    gain {m:+.3f} [{lo:+.3f}, {hi:+.3f}] over {len(one)} images, {k} sequences; better in {(d>1e-9).sum()}, worse in {(d<-1e-9).sum()}")
for f, lab in (("find", "TECHNIQUE, find the corrected mask (top-1)"), ("rank", "TECHNIQUE, rank the 3 model masks (Spearman)")):
    Y = np.loadtxt(r.R / f"workspaces/yoel/judge-router/{f}.csv", delimiter=",", skiprows=1)[:, :len(r.TECH)]
    print(lab); run(Y, r.CID, r.FOLD, r.TECH)
T = list(csv.DictReader(open(r.R / "workspaces/will/per-class/per_image.csv"))); M = ["model_1", "model_2", "model_3"]
for mat in ("Pt", "lamella", "cracks", "vacuum"):
    x = [t for t in T if t["material"] == mat]; full = [t for t in x if all(t["dice_" + m] != "" for m in M)]
    print(f"MASK SOURCE, {mat} (Dice): {len(x)} rows, {len(full)} with all three;", {m: sum(t['dice_'+m] == '' for t in x) for m in M})
    run(np.array([[float(t["dice_" + m]) for m in M] for t in full]), np.array([t["sequence"] for t in full]), np.array([int(t["fold"]) for t in full]), M)
