# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "tabulate"]
# ///
"""Descriptive: each technique alone, per dataset (loop masks): spot AUROC (worst quarter) with one mask and with all
others, and pick quality lost. Direction fixed by the technique's design (higher = better; two-sided = distance from the
median). Also vesicles without the broken 2D-three-directions model. Not used to choose anything."""
import sys
import numpy as np, pandas as pd
import compare as K
C, M, _ = K.load("loop")
S = pd.read_csv(K.D / "scores.csv.gz"); Kt = pd.read_csv(K.D / "techniques.csv").set_index("technique")
mx = S.groupby("mask_id").n_others.transform("max")
rows = []
for drop in (False, True):
    for ds in sorted(M.dataset.unique()):
        Md = M[M.dataset == ds].set_index("mask_id")
        if drop: Md = Md[Md.recipe != "u2d_3dir"]
        cut = Md.true_quality.quantile(.25)
        for setting, sel in (("zero", S.n_others == 0), ("many", S.n_others == mx)):
            W = S[sel & S.mask_id.isin(Md.index) & (S.status == "ok")].pivot_table(index="mask_id", columns="technique", values="value")
            q = Md.loc[W.index, "true_quality"].values; case = Md.loc[W.index, "case"].values
            for t in W.columns:
                v = W[t].values.copy()
                if np.isnan(v).mean() > .5: continue
                if Kt.loc[t, "needs_ranges"] == 1: v = -np.abs(v - np.nanmedian(v))
                v = np.nan_to_num(v, nan=np.nanmin(v))
                d = pd.DataFrame(dict(s=v + 1e-9 * np.random.default_rng(0).random(len(v)), q=q, c=case))
                lost = d.groupby("c").apply(lambda g: g.q.max() - g.q.iloc[int(np.argmax(g.s.values))], include_groups=False).mean()
                rows.append(dict(ds=ds + (" -3dir" if drop else ""), setting=setting, technique=t, spot=K.auroc(v, q < cut), pick_lost=lost))
r = pd.DataFrame(rows)
print(r.pivot_table(index="technique", columns=["ds", "setting"], values="spot").round(2).to_markdown())
import json
J = {t: {f"{d}|{st}": {"spot": None if pd.isna(v.spot) else round(float(v.spot), 3), "pick": round(float(v.pick_lost), 4)} for (d, st), v in g.set_index(["ds", "setting"]).iterrows()}
     for t, g in r.groupby("technique")}
json.dump(J, open(K.D / "out" / "per_tech.json", "w"), indent=0)
print(); print(r[r.setting == "many"].pivot_table(index="technique", columns="ds", values="pick_lost").round(4).to_markdown())
