# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pandas", "scipy", "tifffile", "imagecodecs"]
# ///
"""Is the best no-difference method above luck? 33 were looked at on the same 5 volumes, so the best of them flatters itself.
Shuffle the true Dice inside each volume 2000 times and see what the best of the 33 scores then.  uv run workspaces/will/pick-best/luck_check.py"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import compare_methods as C
T = {c: C.table(c) for c in C.CASES}
nd = [m for m, g in C.GROUP.items() if g.startswith("no difference") and all(m in t and not t[m].isna().any() for t in T.values())]
print(len(nd), "no-difference methods")
R = {c: t[nd].rank().values for c, t in T.items()}
def stat(perm):
    rho, lost = [], []
    for c, t in T.items():
        q = t.true_dice.values[perm[c]]; r = pd.Series(q).rank().values
        X = R[c]; rho.append([np.corrcoef(X[:, j], r)[0, 1] if X[:, j].std() else 0 for j in range(X.shape[1])])
        lost.append(q.max() - q[X.argmax(0)])
    return np.mean(rho, 0), np.mean(lost, 0)
rng = np.random.default_rng(0)
o, l = stat({c: np.arange(8) for c in T})
print("observed best order", nd[o.argmax()], o.max().round(3), "| best lost", nd[l.argmin()], l.min().round(4))
N = [stat({c: rng.permutation(8) for c in T}) for _ in range(2000)]
mo = np.array([n[0].max() for n in N]); ml = np.array([n[1].min() for n in N])
print("luck, best of all by order: median %.2f, 95th %.2f; share of shuffles reaching the observed %.3f" % (np.median(mo), np.quantile(mo, .95), (mo >= o.max()).mean()))
print("luck, best of all by Dice lost: median %.3f, 5th %.3f; share reaching observed %.3f" % (np.median(ml), np.quantile(ml, .05), (ml <= l.min()).mean()))
so = np.array([n[0] for n in N])
for m in ("fit_fisher", "shape_thickness_cv", "combo_image_only", "cnn_dice_hat", "one_mask"):
    j = nd.index(m); print(m, "order %.2f, one method alone by luck 95th %.2f, p %.3f" % (o[j], np.quantile(so[:, j], .95), (so[:, j] >= o[j]).mean()))
