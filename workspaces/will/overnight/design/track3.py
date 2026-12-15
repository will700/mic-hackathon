# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "tabulate"]
# ///
"""Track 3 / question 2: which kinds of mistake does each technique catch? Loop masks, setting 'many' (others available).
For each dataset, technique and kind: AUROC for telling the masks with the most of that mistake (top quarter, among masks
that have it at all) from the rest. Two-sided techniques use distance from the dataset median. 0.5 = blind; shown as
max(AUROC, 1 - AUROC) with the sign kept in a second table, because a technique may catch a kind in either direction.
A kind whose best technique stays under 0.7 is a gap."""
import numpy as np, pandas as pd
import compare as K

C, M, _ = K.load("loop")
S = pd.read_csv(K.D / "scores.csv.gz"); Kt = pd.read_csv(K.D / "techniques.csv").set_index("technique")
mx = S.groupby("mask_id").n_others.transform("max")
S = S[(S.n_others == mx) & (S.status == "ok")]
kinds = ["missing", "extra", "thick", "thin", "class", "merged", "split"]
out = []
for ds in sorted(M.dataset.unique()):
    Md = M[M.dataset == ds].set_index("mask_id")
    W = S[S.mask_id.isin(Md.index)].pivot_table(index="mask_id", columns="technique", values="value")
    W = W.loc[:, W.notna().mean() > 0.9]
    for t in W.columns:
        v = W[t].values
        if Kt.loc[t, "needs_ranges"] == 1: v = -np.abs(v - np.nanmedian(v))
        for k in kinds:
            e = Md.loc[W.index, f"err_{k}"].values.astype(float)
            if np.nanmax(e) <= 0: continue
            bad = e >= np.nanquantile(e[e > 0], 0.75)
            a = K.auroc(v, bad)  # bad masks should score low
            out.append(dict(dataset=ds, technique=t, kind=k, auroc=a))
r = pd.DataFrame(out)
r["strength"] = np.maximum(r.auroc, 1 - r.auroc); r["dir"] = np.where(r.auroc >= 0.5, "+", "-")
tab = r.pivot_table(index="technique", columns=["dataset", "kind"], values="strength").round(2)
print("### How well each technique catches each kind of mistake (AUROC, either direction; 0.5 = blind)\n")
for ds in sorted(r.dataset.unique()):
    t = r[r.dataset == ds].pivot_table(index="technique", columns="kind", values="auroc").round(2)
    print(f"\n#### {ds} (value < 0.5 means it catches the kind in the unexpected direction)\n"); print(t.to_markdown())
    best = r[r.dataset == ds].groupby("kind").strength.max()
    print("\nGaps (best under 0.7):", ", ".join(f"{k} {v:.2f}" for k, v in best.items() if v < 0.7) or "none")
