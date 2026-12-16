"""Fred's idea (16 Dec): compare Yoel's Judge v6 small-set 3D fallback (median pairwise Dice for 3-4 masks)
against Fred's own-score-first (reference) and average-rank rules across k = 2..5 and all masks on the 5+2 labelled 3D volumes."""
import itertools
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, rankdata

H = Path(__file__).resolve().parent
V = pd.read_csv(H.parents[1] / "will/dayrun/reference/validate.csv")
P = pd.read_csv(H / "pairs_3d.csv")

rows = []
for (obj, case), g in V.groupby(["object", "case"]):
    names = list(g["mask"])
    own = dict(zip(g["mask"], g.ref_agree))
    true = dict(zip(g["mask"], g.true_dice))
    D = {}
    for r in P[P.case == case].itertuples():
        D[(r.a, r.b)] = D[(r.b, r.a)] = r.dice
    for k in (2, 3, 4, 5, len(names)):
        if k > len(names):
            continue
        for S in itertools.combinations(names, k):
            t = np.array([true[m] for m in S])
            med_agree = np.array([np.median([D[(m, o)] for o in S if o != m]) for m in S])
            own_sc = np.array([own[m] for m in S])
            sc = {
                "v6 fallback (median Dice)": med_agree,
                "Fred own score (ref)": own_sc,
                "Fred avg rank (ref + med)": (rankdata(med_agree) + rankdata(own_sc)) / 2.0,
            }
            for n, s in sc.items():
                top = np.isclose(s, s.max())
                rows.append(dict(
                    object=obj, case=case, k=k, method=n,
                    spearman=spearmanr(s, t)[0] if k >= 3 and np.ptp(s) > 0 else np.nan,
                    best=(top & np.isclose(t, t.max())).sum() / top.sum(),
                    lost=t.max() - t[top].mean(),
                ))

R = pd.DataFrame(rows)
T = R.groupby(["object", "k", "method", "case"]).mean(numeric_only=True).groupby(["object", "k", "method"]).mean()
pd.set_option("display.width", 240)
for obj in ("vesicle", "placenta"):
    print(f"\n=== {obj.upper()} (Fred's small-set rule vs Judge v6 median-Dice fallback) ===")
    print(T.loc[obj][["spearman", "best", "lost"]].unstack("method").round(3).to_string())
