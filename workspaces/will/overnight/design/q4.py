# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-learn", "tabulate"]
# ///
"""Question 4: what if the kinds of evidence disagree? Loop masks with all other masks. Each pillar's score = mean of its checks after
centring, scaling and orienting them on the other folds (as designs.py). A pillar 'says bad' when it is in its bottom quarter, 'says
good' when in its top half. For every pair of pillars: how many masks they disagree on, and how often each was right (truly bad = worst
quarter). Also: is the spread between pillars itself a sign of a bad mask (AUROC)?"""
import sys, itertools
import numpy as np, pandas as pd
import compare as K
sys.path.insert(0, str(K.D.parent))
import designs as DS  # noqa
C, M, _ = K.load("loop"); M = M.merge(C[["case", "fold"]], on="case")
S = pd.read_csv(K.D / "scores.csv.gz"); Kt = pd.read_csv(K.D / "techniques.csv")
TWO = set(Kt.technique[Kt.needs_ranges == 1]); PIL = dict(zip(Kt.technique, Kt.pillar))
S["setting"] = DS.setting_of(S, None)
rows, spread = [], []
for ds in sorted(M.dataset.unique()):
    Md = M[M.dataset == ds].set_index("mask_id")
    sub = S[S.mask_id.isin(Md.index) & (S.setting == "many") & (S.status == "ok")]
    W = sub.pivot_table(index="mask_id", columns="technique", values="value"); W = W.loc[:, W.notna().mean() > .5]
    cols = list(W.columns); X = W.values; m = Md.loc[W.index]; q = m.true_quality.values; fold = m.fold.values
    P = {p: np.full(len(q), np.nan) for p in ("image_fit", "physics", "disagreement")}
    for f in sorted(set(fold)):
        tr, te = fold != f, fold == f
        Z = DS.Prep(X[tr], q[tr], cols, TWO)(X)
        for p in P:
            idx = [j for j, c in enumerate(cols) if PIL.get(c) == p]
            if idx: P[p][te] = DS.nanmean(Z[te][:, idx])
    bad = q < np.quantile(q, .25)
    R = {p: pd.Series(v).rank(pct=True).values for p, v in P.items()}
    for a, b in itertools.combinations(P, 2):
        da = (R[a] <= .25) & (R[b] >= .5); db = (R[b] <= .25) & (R[a] >= .5)
        rows.append(dict(dataset=ds, pair=f"{a} vs {b}", disagree=int(da.sum() + db.sum()), share_of_masks=(da.sum() + db.sum()) / len(q),
                         first_right=bad[da].mean() if da.any() else np.nan, second_right=bad[db].mean() if db.any() else np.nan))
    sp = np.nanstd(np.stack(list(R.values()), 1), 1)
    spread.append(dict(dataset=ds, spread_AUROC_for_bad=K.auroc(-sp, bad), base_rate_bad=bad.mean()))
print("### Question 4: when two kinds of evidence disagree (one in its worst quarter, the other in its better half), which was right?\n")
print("first_right = share of masks truly bad when the FIRST says bad and the second says good; second_right the reverse.\n")
print(pd.DataFrame(rows).round(2).to_markdown(index=False))
print("\n### Is disagreement between the kinds of evidence a sign of a bad mask? (AUROC; 0.5 = no)\n")
print(pd.DataFrame(spread).round(3).to_markdown(index=False))
