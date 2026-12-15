# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "tabulate"]
# ///
"""R1: is there anything to route? Split each case's masks into two halves (fixed per recipe). The technique that picks
best on half A is used on half B. Does it beat the best fixed technique (chosen on the other folds)?
One-mask techniques only (setting 'zero'), so the halves share no agreement information.
Gain = quality lost by fixed minus quality lost by the half-A winner, on half B, averaged per group; 95% interval by groups.
"""
import numpy as np, pandas as pd
import compare as K

C, M, _ = K.load("loop")
M = M.merge(C[["case", "fold"]], on="case")
S = pd.read_csv(K.D / "scores.csv.gz")
S = S[(S.n_others == 0) & (S.status == "ok")]
out = []
for ds in sorted(M.dataset.unique()):
    Md = M[M.dataset == ds].set_index("mask_id")
    W = S[S.mask_id.isin(Md.index)].pivot_table(index="mask_id", columns="technique", values="value")
    W = W.loc[:, W.notna().mean() > 0.9]
    two = pd.read_csv(K.D / "techniques.csv").set_index("technique").needs_ranges
    m = Md.loc[W.index]
    # two-sided techniques: distance from the training median (fold-wise)
    recs = sorted(m.recipe.unique() if ds != "lamella" else (m.source + m.recipe).unique())
    key = (m.recipe if ds != "lamella" else m.source + m.recipe)
    half = key.map({r: i % 2 for i, r in enumerate(np.random.default_rng(3).permutation(recs))}).values
    rows = []
    for f in sorted(m.fold.unique()):
        tr, te = (m.fold != f).values, (m.fold == f).values
        V = W.values.copy()
        med = np.nanmedian(V[tr], 0)
        for j, t in enumerate(W.columns):
            if two.get(t, 0) == 1: V[:, j] = -np.abs(V[:, j] - med[j])
        q = m.true_quality.values; case = m.case.values

        def lost(j, sel):
            d = pd.DataFrame(dict(s=V[sel, j] + 1e-9 * np.random.default_rng(j).random(sel.sum()), q=q[sel], c=case[sel]))
            return d.groupby("c").apply(lambda g: g.q.max() - g.q.iloc[int(np.nanargmax(np.nan_to_num(g.s.values, nan=-1e9)))], include_groups=False)
        L_tr = np.array([lost(j, tr).mean() for j in range(V.shape[1])])
        fixed = int(np.argmin(L_tr))
        for h in (0, 1):
            A, B = te & (half == h), te & (half != h)
            LA = pd.DataFrame({j: lost(j, A) for j in range(V.shape[1])})
            LB = pd.DataFrame({j: lost(j, B) for j in range(V.shape[1])})
            for c in LA.index.intersection(LB.index):
                la = LA.loc[c].values
                cand = np.flatnonzero(la <= la.min() + 1e-12)
                win = cand[np.argmin(L_tr[cand])]  # ties: the one with the best training record
                rows.append(dict(case=c, group=m[m.case == c].group.iloc[0], gain=LB.loc[c, fixed] - LB.loc[c, win], changed=win != fixed,
                                 fixed=W.columns[fixed], winner=W.columns[win]))
    r = pd.DataFrame(rows)
    g = r.groupby("group").gain.mean()
    bs = [g.sample(len(g), replace=True, random_state=s).mean() for s in range(1000)]
    out.append(dict(dataset=ds, gain=g.mean(), lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5), n_groups=len(g), share_switched=r.changed.mean(),
                    fixed=r.fixed.mode().iloc[0], n_techniques=W.shape[1], mean_lost_fixed=None))
print(pd.DataFrame(out).round(4).to_markdown(index=False))
