# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-learn"]
# ///
"""The decision sheet's test for keeping pillars in the calculation: does `pillars` beat 95% of 200 random groupings of the same
checks into three groups? Same per-fold objective as designs.py (spot: Spearman with quality; pick: minus quality lost), averaged
over folds, per dataset, setting and job."""
import sys
import numpy as np, pandas as pd
import compare as K
sys.path.insert(0, str(K.D.parent))
import designs as DS  # noqa
C, M, Dd = K.load("loop"); rg = pd.read_csv(K.D / "random_groups.csv")
rows = []
for (ds, setting, job), g in rg.groupby(["dataset", "setting", "job"]):
    d = Dd[(Dd.design == "pillars") & (Dd.dataset == ds) & (Dd.setting == setting) & (Dd.job == job)]
    pv = np.mean([DS.job_objective(x.score.values, x.true_quality.values, x.case.values, job) for f, x in d.groupby("fold") if f >= 0])
    draws = g.groupby("draw").value.mean()
    rows.append(dict(dataset=ds, setting=setting, job=job, pillars=pv, random_median=draws.median(), share_of_random_beaten=(pv > draws).mean()))
r = pd.DataFrame(rows); print(r.round(3).to_string(index=False)); print("\nbeats 95% of random groupings in", (r.share_of_random_beaten >= .95).sum(), "of", len(r))
