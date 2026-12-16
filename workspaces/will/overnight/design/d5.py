# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-learn", "tabulate"]
# ///
"""D5: how many checks do we need? Forward selection (equal-weight average of oriented checks), chosen on the training
folds, one check at a time up to 8; the left-out folds give the score at each size. Spot = AUROC for the worst quarter,
pick = quality lost. Also lists which checks were added first (most common across folds)."""
import sys
import numpy as np, pandas as pd
import compare as K
sys.path.insert(0, str(K.D.parent))
import designs as DS  # noqa

C, M, _ = K.load("loop")
M = M.merge(C[["case", "fold"]], on="case")
S = pd.read_csv(K.D / "scores.csv.gz"); Kt = pd.read_csv(K.D / "techniques.csv")
TWO = set(Kt.technique[Kt.needs_ranges == 1])
S["setting"] = DS.setting_of(S, None)
rows, firsts = [], []
for ds in sorted(M.dataset.unique()):
    Md = M[M.dataset == ds].set_index("mask_id"); cut = Md.true_quality.quantile(.25)
    for setting in ("zero", "many"):
        sub = S[S.mask_id.isin(Md.index) & (S.setting == setting) & (S.status == "ok")]
        W = sub.pivot_table(index="mask_id", columns="technique", values="value"); W = W.loc[:, W.notna().mean() > .5]
        cols = list(W.columns); X = W.values; m = Md.loc[W.index]
        q, case, fold = m.true_quality.values, m.case.values, m.fold.values
        for job in (("spot", "pick") if setting == "many" else ("spot",)):
            res = {k: np.full(len(q), np.nan) for k in range(1, 9)}
            for f in sorted(set(fold)):
                tr, te = fold != f, fold == f
                P = DS.Prep(X[tr], q[tr], cols, TWO); Z = P(X)
                chosen = []
                for k in range(1, 9):
                    cand = [j for j in range(len(cols)) if j not in chosen]
                    if not cand: break
                    j = max(cand, key=lambda j: DS.job_objective(DS.nanmean(Z[tr][:, chosen + [j]]), q[tr], case[tr], job))
                    chosen.append(j); res[k][te] = DS.nanmean(Z[te][:, chosen])
                firsts.append(dict(dataset=ds, setting=setting, job=job, fold=f, order=" > ".join(cols[j] for j in chosen[:4])))
            for k, s in res.items():
                if np.isnan(s).all(): continue
                if job == "spot":
                    v = K.auroc(s, q < cut)
                else:
                    d = pd.DataFrame(dict(s=s + 1e-9 * np.random.default_rng(0).random(len(s)), q=q, c=case))
                    v = d.groupby("c").apply(lambda g: g.q.max() - g.q.iloc[int(np.argmax(g.s.values))], include_groups=False).mean()
                rows.append(dict(dataset=ds, setting=setting, job=job, k=k, value=v))
r = pd.DataFrame(rows)
print("### D5: score on left-out folds after adding k checks (spot: AUROC, higher better; pick: quality lost, lower better)\n")
print(r.pivot_table(index=["job", "setting", "dataset"], columns="k", values="value").round(3).to_markdown())
print("\n### Order the checks were added (per fold)\n")
print(pd.DataFrame(firsts).groupby(["dataset", "setting", "job"]).order.agg(lambda x: x.value_counts().index[0] + f"  ({x.value_counts().iloc[0]}/{len(x)} folds)").to_markdown())
