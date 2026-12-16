# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-learn", "tabulate"]
# ///
"""Failure mode (notes/failures.md): with one mask, a drawing style unlike most masks is flagged although it is good. Test: put each
one-mask check on the scale of the SAME source's values (its median and spread on the other folds; label-free), then average as `flat`.
A lab with a history of one model's masks has exactly this. Compared with the plain `flat` on the same loop masks (spot, worst quarter)."""
import sys
import numpy as np, pandas as pd
import compare as K
sys.path.insert(0, str(K.D.parent))
import designs as DS  # noqa
C, M, _ = K.load("loop"); M = M.merge(C[["case", "fold"]], on="case")
S = pd.read_csv(K.D / "scores.csv.gz"); Kt = pd.read_csv(K.D / "techniques.csv"); TWO = set(Kt.technique[Kt.needs_ranges == 1])
S = S[(S.n_others == 0) & (S.status == "ok")]
rows = []
for ds in sorted(M.dataset.unique()):
    Md = M[M.dataset == ds].set_index("mask_id")
    W = S[S.mask_id.isin(Md.index)].pivot_table(index="mask_id", columns="technique", values="value"); W = W.loc[:, W.notna().mean() > .5]
    cols = list(W.columns); X = W.values; m = Md.loc[W.index]; q = m.true_quality.values; fold = m.fold.values
    src = (m.source + "|" + m.recipe).values; cut = np.quantile(q, .25)
    flat = np.full(len(q), np.nan); per = np.full(len(q), np.nan)
    for f in sorted(set(fold)):
        tr, te = fold != f, fold == f
        P = DS.Prep(X[tr], q[tr], cols, TWO); flat[te] = DS.nanmean(P(X)[te])
        Z = np.full(X.shape, np.nan)
        for s_ in np.unique(src[te]):
            a, b = tr & (src == s_), te & (src == s_)
            if a.sum() < 5: Z[b] = P(X)[b]; continue
            med = np.nanmedian(X[a], 0); iqr = np.nanpercentile(X[a], 75, 0) - np.nanpercentile(X[a], 25, 0); iqr = np.where(~(iqr > 0), np.nanstd(X[a], 0) + 1e-9, iqr)
            z = (X[b] - med) / iqr
            z[:, P.ts] = -np.abs(z[:, P.ts])
            Z[b] = np.clip(z, -6, 6) * P.sign
        per[te] = DS.nanmean(Z[te])
    rows.append(dict(dataset=ds, flat=K.auroc(flat, q < cut), per_source=K.auroc(per, q < cut), n_sources=len(set(src))))
print("### One mask: normal ranges per mask source (label-free, other folds) against the shared range (spot AUROC)\n")
print(pd.DataFrame(rows).round(3).to_markdown(index=False))
