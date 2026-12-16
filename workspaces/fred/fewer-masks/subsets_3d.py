"""Fewer masks, 3D: rank by agreement (mean Dice with the others in the group) or by each mask's own score (Dice with Will's reference
model, workspaces/will/dayrun/reference/validate.csv), or the average of the two ranks. Every group of k masks of each labelled volume.
Per group: Spearman with true Dice (k >= 3), truly best picked (ties shared), Dice lost by the pick. Mean over groups, then over volumes.
"""
import itertools
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
H = Path(__file__).parent
V = pd.read_csv(H.parents[1] / "will/dayrun/reference/validate.csv")
P = pd.read_csv(H / "pairs_3d.csv")
rows = []
for (obj, case), g in V.groupby(["object", "case"]):
    names = list(g["mask"]); own = dict(zip(g["mask"], g.ref_agree)); true = dict(zip(g["mask"], g.true_dice))
    D = {}
    for r in P[P.case == case].itertuples():
        D[(r.a, r.b)] = D[(r.b, r.a)] = r.dice
    for k in range(2, len(names) + 1):
        for S in itertools.combinations(names, k):
            t = np.array([true[m] for m in S])
            sc = {"agreement": np.array([np.mean([D[(m, o)] for o in S if o != m]) for m in S]),
                  "own score": np.array([own[m] for m in S])}
            sc["average rank"] = (rankdata(sc["agreement"]) + rankdata(sc["own score"])) / 2
            for n, s in sc.items():
                top = np.isclose(s, s.max())
                rows.append(dict(object=obj, case=case, k=k, method=n,
                                 spearman=spearmanr(s, t)[0] if k >= 3 and np.ptp(s) > 0 else np.nan,
                                 best=(top & np.isclose(t, t.max())).sum() / top.sum(), lost=t.max() - t[top].mean()))
R = pd.DataFrame(rows)
R.to_csv(H / "subsets_3d.csv", index=False)
T = R.groupby(["object", "k", "method", "case"]).mean(numeric_only=True).groupby(["object", "k", "method"]).mean()
pd.set_option("display.width", 200)
for obj in ("vesicle", "placenta"):
    print(f"\n== {obj}: mean over groups, then over the labelled volumes")
    print(T.loc[obj].unstack("method").round(3).to_string())
    # spread over volumes at small k: worst volume
    W = R[R.object == obj].groupby(["k", "method", "case"]).spearman.mean().groupby(["k", "method"]).min().unstack()
    print("worst volume, spearman:"); print(W.round(2).to_string())
