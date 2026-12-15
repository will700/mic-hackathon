# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy","scipy","tifffile","imagecodecs","scikit-learn"]
# ///
"""Can features of the IMAGE tell us which technique to trust? Lamella dev only, saved scores from Will's sweep.
Run from the repo root: uv run workspaces/yoel/judge-router/router.py
Everything is grouped CV on dev_folds; every choice (fixed technique too) is made on the four training folds."""
import csv, json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, tifffile
from scipy import ndimage as ndi
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

R = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists()); LAM = R / "data/fibsem"
sp = json.load(open(R / "shared/splits/lamella_split.json")); DEV = sorted(sp["dev"])
FOLD = np.array([next(int(f[-1]) for f, v in sp["dev_folds"].items() if i in v) for i in DEV])
CL = {i: c for c in sp["clusters"] for i in c["ids"]}; CID = np.array([CL[i]["cluster_id"] for i in DEV]); U = np.unique(CID)
W = np.array([1 / (CID == c).sum() for c in CID])
rows = {r["image_id"]: r for r in csv.DictReader(open(LAM / "data.csv"))}
key = {r["image_id"]: r for r in csv.DictReader(open(LAM / "key.csv"))}
# fixed before looking at any router result: one or two per family
TECH = ["fit_intensity3", "energy_l5", "boundary_smooth", "neg_components", "neg_vacuum_area", "edge_on_boundary", "agree", "fit_band30"]
IMG = ["bits", "px_nm", "mean", "std", "skew", "dark_frac", "p5_p95", "noise", "sharpness", "stripes", "coarse_fine"]
MSK = ["disputed", "vacuum", "lamella", "pt", "cracks"]

def one(i):
    r = rows[i]; a = tifffile.imread(LAM / r["image"]); a = a[..., 0] if a.ndim == 3 else a
    top = np.iinfo(a.dtype).max; bits = a.dtype.itemsize * 8; a = a.astype(np.float32)
    raw = a.mean() / top; lo, hi = np.percentile(a, [1, 99]); n = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
    hp = n - ndi.gaussian_filter(n, 1); gx, gy = ndi.sobel(ndi.gaussian_filter(n, 1), 1), ndi.sobel(ndi.gaussian_filter(n, 1), 0)
    f = [bits, CL[i]["px_nm"], n.mean(), n.std(), ((n - n.mean()) ** 3).mean() / n.std() ** 3, (n < .15).mean(), (hi - lo) / top,
         np.median(np.abs(hp)), np.hypot(gx, gy).mean(), np.abs(gx).mean() / np.abs(gy).mean(),
         ndi.gaussian_filter(n, 16).std() / (n - ndi.gaussian_filter(n, 4)).std()]
    L = np.stack([tifffile.imread(LAM / r["label_" + s])[::2, ::2] for s in "ABCD"])
    pm = np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)  # same order as Will's saved scores
    L = L[pm]; roles = np.array([key[i][s] for s in "ABCD"])[pm]; p = int(np.flatnonzero(roles == "proofread")[0])
    acc = (L == L[p]).mean((1, 2)); m = [c for c in range(4) if c != p]
    a4 = [np.mean([(L[c] == L[d]).mean() for d in range(4) if d != c]) for c in range(4)]
    a3 = [np.mean([(L[c] == L[d]).mean() for d in m if d != c]) for c in range(4)]   # proofread never votes
    return f, [(L != L[0]).any(0).mean()] + [(L == k).mean() for k in (0, 2, 1, 3)], p, acc, a4, a3

def ev(u, w=W): return (u * w).sum() / w.sum()
def boot(d, n=4000):  # resample sequences
    per = np.array([d[CID == c].mean() for c in U]); g = np.random.default_rng(1).integers(0, len(U), (n, len(U)))
    return np.quantile(per[g].mean(1), [.025, .975])
def route(make, F, Y):
    out = np.zeros(len(Y), int)
    for f in range(5):
        t = FOLD != f; m = make()
        kw = {"sample_weight": W[t]} if isinstance(m, RandomForestRegressor) else {}
        out[~t] = m.fit(F[t], Y[t], **kw).predict(F[~t]).argmax(1)
    return Y[np.arange(len(Y)), out], out
def stump(F, Y):  # best "if feature > cut use X else Y", chosen on the training folds
    out = np.zeros(len(Y), int)
    for f in range(5):
        t = FOLD != f; best = (-9,)
        for k in range(F.shape[1]):
            for c in np.unique(np.quantile(F[t, k], np.linspace(.1, .9, 9))):
                hi = F[t, k] > c; A = (Y[t] * W[t, None]); s1, s0 = A[hi].sum(0), A[~hi].sum(0)
                v = s1.max() + s0.max()
                if v > best[0] + 1e-9: best = (v, k, c, s1.argmax(), s0.argmax())
        _, k, c, x1, x0 = best; out[~t] = np.where(F[~t, k] > c, x1, x0)
        print(f"    fold {f}: if {NAMES[k]} > {c:.3g} use {TECH[x1]} else {TECH[x0]}")
    return Y[np.arange(len(Y)), out]

if __name__ == "__main__":
    with ProcessPoolExecutor() as ex: D = list(ex.map(one, DEV))
    FI = np.array([d[0] for d in D], float); FA = np.c_[FI, np.array([d[1] for d in D])]
    S = json.load(open(R / "workspaces/will/sweep-lamella/scores.json")); P = np.array([d[2] for d in D]); acc = np.array([d[3] for d in D])
    X = {t: np.array([S[t][i] for i in DEV], float) for t in TECH if t != "agree"}
    assert np.allclose([S["agree_pixels"][i] for i in DEV], [d[4] for d in D], atol=5e-3), "candidate order does not match the saved scores"
    rng = np.random.default_rng(0); q = np.arange(len(DEV)); zs = lambda v: (v - v.mean(1, keepdims=True)) / (v.std(1, keepdims=True) + 1e-12)
    print(len(DEV), "images", len(U), "sequences")
    for task in ("find the corrected mask among 4 (top-1, chance .25)", "rank the 3 model masks by accuracy (Spearman, chance 0)"):
        A = task.startswith("find"); X["agree"] = np.array([d[4 if A else 5] for d in D])
        def util(s):
            if A: return ((s + rng.uniform(0, 1e-9, s.shape)).argmax(1) == P).astype(float)
            return np.array([np.nan_to_num(spearmanr(np.delete(s[n], P[n]), np.delete(acc[n], P[n])).statistic) if np.ptp(np.delete(s[n], P[n])) > 0 and np.ptp(np.delete(acc[n], P[n])) > 0 else 0. for n in q])
        Y = np.stack([util(X[t]) for t in TECH], 1); print("\n==", task, "; weighted so each sequence counts once")
        for t, y in zip(TECH, Y.T): print(f"  {t:18s} {ev(y):+.3f}")
        fx = np.zeros(len(DEV))
        for f in range(5):
            t = FOLD != f; fx[~t] = Y[~t, (Y[t] * W[t, None]).sum(0).argmax()]
        print(f"  FIXED best (picked on training folds) {ev(fx):+.3f}")
        def rep(n, u): d = u - fx; lo, hi = boot(d); print(f"  {n:46s} {ev(u):+.3f}  gain {ev(d):+.3f} [{lo:+.3f}, {hi:+.3f}]  folds", [f"{(d[FOLD==f]*W[FOLD==f]).sum()/W[FOLD==f].sum():+.2f}" for f in range(5)])
        rep("plain sum of energy_l5 + boundary_smooth", util(zs(X["energy_l5"]) + zs(X["boundary_smooth"])))
        rep("plain sum of all 8", util(sum(zs(X[t]) for t in TECH)))
        rf = lambda: RandomForestRegressor(300, min_samples_leaf=5, random_state=0, n_jobs=-1); kn = lambda: make_pipeline(StandardScaler(), KNeighborsRegressor(9))
        for lab, F in (("image features", FI), ("image + mask features", FA)):
            NAMES = IMG + MSK
            rep(f"ROUTER forest, {lab}", route(rf, F, Y)[0]); rep(f"ROUTER nearest images, {lab}", route(kn, F, Y)[0]); rep(f"ROUTER one rule, {lab}", stump(F, Y))
        # null: hand each image another image's features, then route the same way
        g = ev(route(rf, FI, Y)[0]); nul = []
        small = lambda: RandomForestRegressor(100, min_samples_leaf=5, random_state=0, n_jobs=-1)
        for _ in range(40):
            o = rng.permutation(U); F = FI.copy()
            for c, e in zip(U, o): F[CID == c] = FI[rng.choice(np.flatnonzero(CID == e), (CID == c).sum())]
            nul.append(ev(route(small, F, Y)[0]))
        print(f"  forest {g:+.3f} against shuffled features: mean {np.mean(nul):+.3f}, 5-95% {np.quantile(nul,.05):+.3f} to {np.quantile(nul,.95):+.3f}")
        # ceilings
        multi = np.array([(CID == c).sum() > 1 for c in CID]); lo = np.zeros(len(DEV))
        for n in q[multi]:
            o = (CID == CID[n]) & (q != n); lo[n] = Y[n, (Y[o].mean(0) + 1e-6 * Y.mean(0)).argmax()]
        print(f"  ceiling, perfect pick per image (uses the answer) {ev(Y.max(1)):+.3f}")
        Z = np.stack([rng.permuted(y) for y in Y.T], 1); print(f"  same ceiling if techniques failed at random        {ev(Z.max(1)):+.3f}")
        print(f"  {multi.sum()} images with sister frames: technique that won on the sisters {ev(lo[multi], W[multi]):+.3f}, fixed {ev(fx[multi], W[multi]):+.3f}")
        np.savetxt(R / f"workspaces/yoel/judge-router/{'find' if A else 'rank'}.csv", np.c_[Y, FA], fmt="%.5g", delimiter=",", header=",".join(TECH + IMG + MSK), comments="")

    print("\n== which mask source to recommend, per material (Dice, sequences weighted equally, source picked on training folds)")
    T = list(csv.DictReader(open(R / "workspaces/will/per-class/per_image.csv"))); M = ["model_1", "model_2", "model_3"]
    for mat in sorted({r["material"] for r in T}):
        r = [x for x in T if x["material"] == mat and all(x["dice_" + m] for m in M)]
        Y = np.array([[float(x["dice_" + m]) for m in M] for x in r]); c = np.array([x["sequence"] for x in r]); f = np.array([int(x["fold"]) for x in r])
        w = np.array([1 / (c == k).sum() for k in c]); pick = np.zeros(len(r), int)
        for k in range(5): pick[f == k] = (Y[f != k] * w[f != k, None]).sum(0).argmax()
        av = lambda y: (y * w).sum() / w.sum()
        print(f"  {mat:8s} {len(r):3d} images {len(set(c)):2d} seq  " + " ".join(f"{m} {av(Y[:, j]):.3f}" for j, m in enumerate(M)), f" picked on training folds {av(Y[np.arange(len(r)), pick]):.3f} {[M[pick[f==k][0]][-1] if (f==k).any() else '-' for k in range(5)]}  perfect {av(Y.max(1)):.3f}")
