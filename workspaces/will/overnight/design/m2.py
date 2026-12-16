# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scikit-learn", "tabulate"]
# ///
"""M2 (track 5b): can one mask show what kind of method made it, 2D slice by slice or full 3D? One-mask check values only (no
image-level shortcut: values are z-scored within each volume). Leave one recipe family out: train on the other families, predict
the held-out one (2D families: u2d_s*, u2d_short, u2d_small, u2d_lowres, u2d_3dir; 3D: u3d_s*, u3d_few, u3d_long). Loop volumes,
vesicles, placenta and SynapseNet (loop). A lead, not proof: few model families. Not used on the given candidates."""
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from pathlib import Path
import compare as K

rows = []
for d in (K.D, K.D.parent / "design_outside"):
    M = pd.read_csv(d / "masks.csv.gz").merge(pd.read_csv(d / "cases.csv.gz")[["case", "dataset", "part"]], on="case")
    M = M[(M.part == "loop") & M.recipe.str.startswith("u")]
    S = pd.read_csv(d / "scores.csv.gz"); S = S[(S.n_others == 0) & (S.status == "ok") & S.mask_id.isin(M.mask_id)]
    W = S.pivot_table(index="mask_id", columns="technique", values="value")
    m = M.set_index("mask_id").loc[W.index]
    Z = W.groupby(m.case.values).transform(lambda x: (x - x.mean()) / (x.std() + 1e-9))  # within the volume
    Z["dataset"] = m.dataset.values; Z["recipe"] = m.recipe.values; rows.append(Z)
Z = pd.concat(rows)
fam = lambda r: "3D" if r.startswith("u3d") else "2D"
Z["family"] = Z.recipe.map(lambda r: r.replace("_s0", "_s").replace("_s1", "_s").replace("_s2", "_s"))
feats = [c for c in Z.columns if c not in ("dataset", "recipe", "family") and Z[c].notna().mean() > .9]
out = []
for ds in sorted(Z.dataset.unique()):
    z = Z[Z.dataset == ds].fillna(0); y = z.recipe.map(fam).values
    for f in sorted(z.family.unique()):
        tr, te = z.family != f, z.family == f
        if len(set(y[tr])) < 2: continue
        clf = LogisticRegression(C=0.3, max_iter=2000).fit(z.loc[tr, feats], y[tr])
        out.append(dict(dataset=ds, held_out=f, truth=fam(f), n=int(te.sum()), right=float((clf.predict(z.loc[te, feats]) == y[te]).mean())))
r = pd.DataFrame(out)
print("### M2: 2D or 3D method, from one mask, on a recipe family never seen in training\n")
print(r.round(2).to_markdown(index=False))
print("\nmean per dataset:", r.groupby("dataset").right.mean().round(2).to_dict(), " chance about 0.5")
clf = LogisticRegression(C=0.3, max_iter=2000).fit(Z[feats].fillna(0), Z.recipe.map(fam))
print("strongest signs (all data):", sorted(zip(np.round(clf.coef_[0], 2), feats), key=lambda x: -abs(x[0]))[:5], "(positive = 3D)")
