# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "tabulate"]
# ///
"""M1 (track 5b): can we recommend a better method? Loop volumes of vesicles, placenta and SynapseNet; our recipes are the methods.
On the training folds: for each kind of mistake, the recipe with the least of it (true kinds), and the best recipe overall.
On a left-out volume, for each mask: find its main mistake WITHOUT the truth (est_err_* against the vote of the other masks), suggest the
recipe that avoids that kind, and measure the real gain = true quality of the suggested recipe's mask on this volume minus this mask's.
Compare with always suggesting the best recipe overall, and with suggesting nothing. Only masks that are not already the best overall recipe."""
import numpy as np, pandas as pd
import compare as K

KINDS = ["missing", "extra", "thick", "thin"]
rows = []
for d in (K.D, K.D.parent / "design_outside"):
    M = pd.read_csv(d / "masks.csv.gz").merge(pd.read_csv(d / "cases.csv.gz")[["case", "dataset", "part", "fold"]], on="case")
    M = M[(M.part == "loop") & M.recipe.str.startswith("u")].copy()
    if d.name == "design_outside": M["fold"] = M.case.map(lambda c: hash(c) % 5)
    for ds, Md in M.groupby("dataset"):
        for f in sorted(Md.fold.unique()):
            tr, te = Md[Md.fold != f], Md[Md.fold == f]
            best_all = tr.groupby("recipe").true_quality.mean().idxmax()
            best_for = {k: tr.groupby("recipe")[f"err_{k}"].mean().idxmin() for k in KINDS}
            for c, g in te.groupby("case"):
                q = g.set_index("recipe").true_quality
                for _, r in g.iterrows():
                    if r.recipe == best_all: continue
                    est = r[[f"est_err_{k}" for k in KINDS]].astype(float)
                    k = est.idxmax()[8:] if est.notna().any() else None
                    sug = best_for.get(k, best_all)
                    rows.append(dict(dataset=ds, case=c, recipe=r.recipe, kind=k, suggested=sug,
                                     gain_kind=q.get(sug, np.nan) - r.true_quality, gain_best=q.get(best_all, np.nan) - r.true_quality))
r = pd.DataFrame(rows).dropna()
out = []
for ds, g in r.groupby("dataset"):
    v = g.groupby("case")[["gain_kind", "gain_best"]].mean(); diff = v.gain_kind - v.gain_best
    bs = [diff.sample(len(diff), replace=True, random_state=s).mean() for s in range(1000)]
    out.append(dict(dataset=ds, gain_suggest_by_mistake=v.gain_kind.mean(), gain_always_best=v.gain_best.mean(), difference=diff.mean(),
                    lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5), n_volumes=len(v), share_suggest_differs=(g.suggested != g.recipe).mean()))
print("### M1: suggest the method that avoids the mask's main mistake (found without the truth) vs always the best method\n")
print(pd.DataFrame(out).round(4).to_markdown(index=False))
