# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "tabulate"]
# ///
"""Step 1 of the loop: the scorer gives chance for random scores, a perfect score for the truth, and reproduces a known
result (lamella, agreement among the three given models, spot the worst quarter: AUROC about 0.93)."""
import numpy as np, pandas as pd
import compare as K

C, M, Dd = K.load("loop")
out = []
for setting in ("zero", "many"):
    base = Dd[(Dd.design == "flat") & (Dd.job == "spot") & (Dd.setting == setting)].copy()
    for name, s in (("random", np.random.default_rng(5).random(len(base))), ("truth", base.true_quality.values)):
        d = base.assign(design="one_check", score=s)
        t, *_ = K.table(pd.concat([d, Dd[(Dd.job == "spot") & (Dd.setting == setting) & (Dd.design != "one_check")]]), M, "spot", setting)
        out.append((f"spot {setting}: {name}", round(t.loc["one_check", "overall"], 3)))
pk = Dd[(Dd.design == "flat") & (Dd.job == "pick") & (Dd.setting == "many")].copy()
for name, s in (("random", np.random.default_rng(5).random(len(pk))), ("truth", pk.true_quality.values)):
    d = pk.assign(design="one_check", score=s)
    t, *_ = K.table(pd.concat([d, Dd[(Dd.job == "pick") & (Dd.setting == "many") & (Dd.design != "one_check")]]), M, "pick", "many")
    out.append((f"pick many: {name}, quality lost / top-1", (round(t.loc["one_check", "overall"], 4), round(t.loc["one_check", "lamella_hit"], 3))))
# known result: agreement among the 3 given lamella models, bad = worst quarter of those 3 x 132 masks
S = pd.read_csv(K.D / "scores.csv.gz")
g = M[(M.dataset == "lamella") & (M.recipe == "given")]
import sys, os
sys.path.insert(0, str(K.D.parent))
from build_tables import lamella_case  # noqa
import techniques as T
vals = []
for case, gg in g.groupby("case"):
    img, masks, truth, *_ = lamella_case(case)
    gm = [m for m in masks if m["recipe"] == "given"]
    for m in gm:
        oth = [o["m"] for o in gm if o is not m]
        vals.append((m["mask_id"], np.mean([(o == m["m"]).mean() for o in oth])))
v = pd.DataFrame(vals, columns=["mask_id", "agree"]).merge(g[["mask_id", "true_quality"]])
a = K.auroc(v.agree, v.true_quality < v.true_quality.quantile(0.25))
out.append(("lamella: matching pixels with the other 2 given models, AUROC worst quarter (known 0.93)", round(a, 3)))
for k, x in out:
    print(f"- {k}: {x}")
