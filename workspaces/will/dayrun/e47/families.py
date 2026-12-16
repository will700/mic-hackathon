# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy"]
# ///
"""E47b: near-copies. Among our 11 own vesicle masks per volume (E47 cache, no copies added), do members of a seed family (u2d_s0/s1/s2: same recipe,
three seeds; u3d_s0/s1: two seeds) rank higher under v6's STAPLE than their true quality warrants, compared with median overlap?
Rank bias = rank by score minus rank by truth (negative = placed higher than deserved), averaged over volumes, interval from redrawing volumes.
usage (repo root): uv run workspaces/will/dayrun/e47/families.py"""
import glob, json, os
import numpy as np, pandas as pd
from scipy.stats import rankdata
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../.."))
FAM = {"u2d_s0": "2D seeds", "u2d_s1": "2D seeds", "u2d_s2": "2D seeds", "u3d_s0": "3D seeds", "u3d_s1": "3D seeds"}
R = []
for f in glob.glob(f"{REPO}/data/_work/dayrun/e47/*.json"):
    d = json.load(open(f))
    for r in d["rows"]:
        if r["kind"] != "own" or r["copies"] != 0: continue
        t = -np.array(r["truth"]); rt = rankdata(t)
        for rule in ("staple", "median"):
            rs = rankdata(-np.array(r[rule]))
            for k, a, b in zip(r["ids"], rs, rt):
                R.append(dict(case=d["case"], rule=rule, group=FAM.get(k.split("/")[1], "others"), bias=a - b))
R = pd.DataFrame(R); rng = np.random.default_rng(0); out = []
for (rule, grp), g in R.groupby(["rule", "group"]):
    v = g.groupby("case").bias.mean().values; bs = [rng.choice(v, len(v)).mean() for _ in range(2000)]
    out.append(f"| {rule} | {grp} | {v.mean():+.2f} ({np.percentile(bs, 2.5):+.2f} to {np.percentile(bs, 97.5):+.2f}) |")
txt = "| rule | masks | rank bias (negative = placed higher than its truth) |\n|---|---|---|\n" + "\n".join(out); print(txt)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "report_e47b_tables.md"), "w").write(txt)
