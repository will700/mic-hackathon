# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "scikit-learn"]
# ///
"""Combine signals with a model trained on the dev folds (group CV: train on 4 folds, test on the 5th, so the
milling-sequence clusters never straddle train and test). Per image, each signal is turned into within-image
z-scores across the 4 candidates. Model: logistic regression "is this the proofread one", or a small boosted tree.
Also a no-training combination: the mean within-image z-score of a fixed signal set.
Usage: uv run meta.py   (reads scores.json from run_sweep.py)"""
import json
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
import harness as h

S = json.load(open("scores.json"))
names = sorted(n for n in S if all(S[n].get(i) is not None for i in h.DEV))
T = h._truth()
def z(v):
    v = np.asarray(v, float); s = v.std(); return (v - v.mean()) / s if s > 0 else v * 0
rows = {i: np.stack([z(S[n][i]) for n in names], 1) for i in h.DEV}      # (4, n_signals)
bits = {i: T[i]["bits"] for i in h.DEV}

def cv(make, feats=lambda i, M: M):
    out = {}
    for f in range(5):
        tr = [i for i in h.DEV if h.FOLD[i] != f]; te = [i for i in h.DEV if h.FOLD[i] == f]
        X = np.concatenate([feats(i, rows[i]) for i in tr]); y = np.concatenate([np.arange(4) == T[i]["p"] for i in tr])
        m = make().fit(X, y)
        for i in te: out[i] = m.predict_proba(feats(i, rows[i]))[:, 1].tolist()
    return out

with16 = lambda i, M: np.concatenate([M, M * (bits[i] == 16)], 1)   # separate weights for 16-bit images
res = {
    "meta_logreg": h.evaluate(cv(lambda: LogisticRegression(C=0.1, max_iter=2000))),
    "meta_logreg_bitdepth": h.evaluate(cv(lambda: LogisticRegression(C=0.1, max_iter=2000), with16)),
    "meta_gbm": h.evaluate(cv(lambda: HistGradientBoostingClassifier(max_depth=3, max_iter=100, learning_rate=0.05))),
    "meta_gbm_bitdepth": h.evaluate(cv(lambda: HistGradientBoostingClassifier(max_depth=3, max_iter=100, learning_rate=0.05), with16)),
}
fixed = ["energy_l5", "boundary_smooth", "neg_components"]   # picked from the 117-image dev table, before the split grew to 132
res["sum_z_energy+smooth+components"] = h.evaluate({i: rows[i][:, [names.index(n) for n in fixed]].sum(1).tolist() for i in h.DEV})
fixed2 = ["energy_l5", "boundary_smooth"]
res["sum_z_energy+smooth"] = h.evaluate({i: rows[i][:, [names.index(n) for n in fixed2]].sum(1).tolist() for i in h.DEV})
# which signals does the logistic model lean on? (fit on all dev, descriptive only)
X = np.concatenate([rows[i] for i in h.DEV]); y = np.concatenate([np.arange(4) == T[i]["p"] for i in h.DEV])
w = LogisticRegression(C=0.1, max_iter=2000).fit(X, y).coef_[0]
for n, m in res.items():
    print(f"{n:34s} top1 {m['top1']:.1%} rank {m['mean_rank']:.2f} rho {m['rho']:+.2f} 8b {m['top1_8bit']:.0%} 16b {m['top1_16bit']:.0%} folds " + " ".join(f"{x:.0%}" for x in m["folds"]))
print("logistic weights (all dev, descriptive):", ", ".join(f"{names[k]} {w[k]:+.2f}" for k in np.argsort(-np.abs(w))[:8]))
json.dump(res, open("meta_results.json", "w"), indent=1)
