# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scikit-learn"]
# ///
"""E4 of the day run: reverse classification accuracy (Valindria et al. 2017, arXiv 1702.03407) for ONE lamella mask.

usage: uv run rca.py WORKERS        -> data/_work/dayrun/e4/{image}.json
For each candidate mask on a dev image: train a pixel classifier on this image with the candidate as if it were true (19 pixel
features from the 15 Dec sweep cache, data/_work/sweep_lamella; gradient boosting on 20k pixels), apply it to the K most similar dev
images from OTHER folds (so other milling sequences), and score it against their corrected (proofread) labels.
  rca_max  : best mean-IoU over the K reference images (the paper's choice)
  rca_mean : mean over the K
The corrected labels used are only those of reference images in other folds; this image's own corrected mask is a candidate like the
others and is never used as a reference for itself. Masks: the 4 given (3 models + the corrected one) and our 8 fold models.
"""
import csv, json, os, sys, time
from multiprocessing import Pool
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
OUT = os.path.join(REPO, "data/_work/dayrun/e4"); SW = os.path.join(REPO, "data/_work/sweep_lamella"); W = os.path.join(REPO, "data/_work/overnight")
SP = json.load(open(os.path.join(REPO, "shared/splits/lamella_split.json")))
FOLD = {i: int(f.split("_")[1]) for f, ids in SP["dev_folds"].items() for i in ids}
DEV = sorted(SP["dev"]); K = 5
KEY = {r["image_id"]: r for r in csv.DictReader(open(os.path.join(REPO, "data/fibsem/key.csv")))}
LRECIPES = ["l_s0", "l_s1", "l_short", "l_small", "l_lowres", "l_8bit", "l_few", "l_noaug"]


def load(i):
    z = np.load(f"{SW}/{i}.npz"); perm = np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)
    roles = np.array([KEY[i][s] for s in "ABCD"])[perm]; L = z["L"]
    return z["X"], {roles[k]: L[:, k] for k in range(4)}


def descriptor(i):
    X = np.load(f"{SW}/{i}.npz")["X"]
    return np.concatenate([X.mean(0), X.std(0)])


def miou(p, t):
    cl = np.unique(t)
    return float(np.mean([((p == c) & (t == c)).sum() / max(((p == c) | (t == c)).sum(), 1) for c in cl]))


def run(i):
    out = f"{OUT}/{i}.json"
    if os.path.exists(out): return i, "cached"
    t0 = time.time()
    D = np.array([descriptor(j) for j in DEV]); mu, sd = D.mean(0), D.std(0) + 1e-9; D = (D - mu) / sd
    me = D[DEV.index(i)]; pool = [k for k, j in enumerate(DEV) if FOLD[j] != FOLD[i]]
    refs = [DEV[k] for k in sorted(pool, key=lambda k: np.sum((D[k] - me) ** 2))[:K]]
    X, roles = load(i)
    masks = {f"{i}/{r}": (r, m) for r, m in roles.items()}
    for r in LRECIPES:
        f = f"{W}/t1/lam/{i}__{r}.npz"
        if os.path.exists(f) and os.path.exists(f"{W}/t1/lam/_done_{r}_f{FOLD[i]}"):
            masks[f"{i}/{r}"] = ("track1", np.load(f)["label"].ravel())
    R = [load(j) for j in refs]; R = [(Xr, lr["proofread"]) for Xr, lr in R]
    rng = np.random.default_rng(0); idx = rng.choice(len(X), 20000, replace=False)
    sub = [rng.choice(len(Xr), 60000, replace=False) for Xr, _ in R]
    res = {}
    for k, (s, m) in masks.items():
        y = m[idx]; cl, n = np.unique(y, return_counts=True); ok = np.isin(y, cl[n >= 20]); y = y[ok]
        if len(np.unique(y)) < 2: res[k] = dict(source=s, rca_max=float("nan"), rca_mean=float("nan")); continue
        clf = HGB(max_iter=60, early_stopping=False, random_state=0).fit(X[idx][ok], y)
        sc = [miou(clf.predict(Xr[q]), lr[q]) for (Xr, lr), q in zip(R, sub)]
        res[k] = dict(source="track1" if s.startswith("l_") else s, rca_max=float(max(sc)), rca_mean=float(np.mean(sc)))
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(case=i, refs=refs, seconds=time.time() - t0, masks=res), open(out + ".tmp", "w")); os.replace(out + ".tmp", out)
    return i, f"{time.time() - t0:.0f}s"


if __name__ == "__main__":
    n = int(sys.argv[1]); todo = sys.argv[2:] or DEV
    with Pool(n) as p:
        for i, s in p.imap_unordered(run, todo):
            print(i, s, flush=True)
