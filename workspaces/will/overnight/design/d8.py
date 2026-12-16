# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-learn", "tabulate"]
# ///
"""D8 / question 10: one recipe for all objects, or one each? For each target dataset, choose the by_job recipe (checks and
their directions) on the OTHER datasets' loop masks; centre and scale each check on the target's own values (label-free).
Compare with the target's own recipe chosen on its other folds (the by_job design), on the same masks.
Spot = AUROC for the worst quarter; pick = quality lost. Optional: python d8.py OUTSIDE_DIR to apply the recipe chosen on all
three datasets to the outside data (SynapseNet)."""
import os, sys
import numpy as np, pandas as pd
import compare as K
sys.path.insert(0, str(K.D.parent))
import designs as DS  # noqa

C, M, Dd = K.load("loop")
S = pd.read_csv(K.D / "scores.csv.gz"); Kt = pd.read_csv(K.D / "techniques.csv")
TWO = set(Kt.technique[Kt.needs_ranges == 1])
S["setting"] = DS.setting_of(S, None)


def mats(S, M, ds, setting, cols=None):
    Md = M[M.dataset == ds].set_index("mask_id")
    sub = S[S.mask_id.isin(Md.index) & (S.setting == setting) & (S.status == "ok")]
    W = sub.pivot_table(index="mask_id", columns="technique", values="value")
    if cols is not None: W = W.reindex(columns=cols)
    m = Md.loc[W.index]
    return W, m.true_quality.values, m.case.values


def z_own(W, cols):  # label-free centre/scale on the dataset's own values
    X = W[cols].values.astype(float); med = np.nanmedian(X, 0)
    iqr = np.nanpercentile(X, 75, 0) - np.nanpercentile(X, 25, 0); iqr = np.where(~(iqr > 0), np.nanstd(X, 0) + 1e-9, iqr)
    Z = (X - med) / iqr
    for j, c in enumerate(cols):
        if c in TWO: Z[:, j] = -np.abs(Z[:, j])
    return np.clip(Z, -6, 6)


def metric(s, q, case, job, cut):
    if job == "spot": return K.auroc(s, q < cut)
    d = pd.DataFrame(dict(s=s + 1e-9 * np.random.default_rng(0).random(len(s)), q=q, c=case))
    return d.groupby("c").apply(lambda g: g.q.max() - g.q.iloc[int(np.argmax(g.s.values))], include_groups=False).mean()


def recipe_from(train_sets, job, cols):
    """Choose signs and up to 3 checks on the given datasets pooled (each z-scored on its own)."""
    Zs, qs, cs = [], [], []
    for W, q, case in train_sets:
        Zs.append(z_own(W, cols)); qs.append((q - np.nanmean(q)) / (np.nanstd(q) + 1e-9)); cs.append(case)
    Z, q, case = np.vstack(Zs), np.concatenate(qs), np.concatenate(cs)
    sign = np.array([np.sign(DS.spearman(Z[:, j], q)) or 1.0 for j in range(len(cols))])
    Z = Z * sign
    use = DS.forward(np.where(np.isnan(Z), np.nan, Z), q, case, job)
    return sign, use


datasets = sorted(M.dataset.unique()); rows = []
for setting in ("zero", "many"):
    allW = {ds: mats(S, M, ds, setting) for ds in datasets}
    cols = sorted(set.intersection(*[set(W.columns[W.notna().mean() > .5]) for W, *_ in allW.values()]))
    for job in (("spot", "pick") if setting == "many" else ("spot",)):
        for tgt in datasets:
            W, q, case = allW[tgt]; cut = np.quantile(q, .25)
            sign, use = recipe_from([(allW[d][0], allW[d][1], allW[d][2]) for d in datasets if d != tgt], job, cols)
            s_other = DS.nanmean((z_own(W, cols) * sign)[:, use])
            own = Dd[(Dd.design == "by_job") & (Dd.job == job) & (Dd.setting == setting) & (Dd.dataset == tgt)].set_index("mask_id").score.reindex(W.index).values
            rows.append(dict(setting=setting, job=job, target=tgt, recipe_from_others=" + ".join(cols[j] for j in use),
                             from_others=metric(s_other, q, case, job, cut), own_recipe=metric(own, q, case, job, cut)))
r = pd.DataFrame(rows)
print("### D8: recipe chosen on the other two datasets, against the target's own (cross-validated) recipe\n")
print(r.round(4).to_markdown(index=False))
if len(sys.argv) > 1:  # outside data
    from pathlib import Path
    O = Path(sys.argv[1]); Mo = pd.read_csv(O / "masks.csv.gz").merge(pd.read_csv(O / "cases.csv.gz")[["case", "dataset", "part"]], on="case")
    Mo = Mo[Mo.part == "loop"]
    if os.environ.get("DROP_RECIPE"): Mo = Mo[Mo.recipe != os.environ["DROP_RECIPE"]]
    So = pd.read_csv(O / "scores.csv.gz"); So["setting"] = DS.setting_of(So, None)
    out = []
    for setting in ("zero", "many"):
        allW = {ds: mats(S, M, ds, setting) for ds in datasets}
        Wo, qo, co = mats(So, Mo, Mo.dataset.iloc[0], setting)
        cols = sorted(set.intersection(*[set(W.columns[W.notna().mean() > .5]) for W, *_ in allW.values()]) & set(Wo.columns[Wo.notna().mean() > .5]))
        for job in (("spot", "pick") if setting == "many" else ("spot",)):
            sign, use = recipe_from(list(allW.values()), job, cols)
            s = DS.nanmean((z_own(Wo, cols) * sign)[:, use])
            per = {c: metric(z_own(Wo, [c])[:, 0] * sign[cols.index(c)], qo, co, job, np.quantile(qo, .25)) for c in cols}
            best = max(per, key=per.get) if job == "spot" else min(per, key=per.get)
            out.append(dict(setting=setting, job=job, recipe=" + ".join(cols[j] for j in use), score=metric(s, qo, co, job, np.quantile(qo, .25)),
                            best_single_in_hindsight=f"{best} {per[best]:.3f}", n_masks=len(qo), n_volumes=len(set(co))))
    print(f"\n### Outside data ({Mo.dataset.iloc[0]}, real labels): the recipe chosen on all three datasets, applied unchanged\n")
    print(pd.DataFrame(out).round(4).to_markdown(index=False))
