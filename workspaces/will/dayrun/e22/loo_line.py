# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""Audit fix (16 Dec): the E12 bad line took given masks' Dice with a vote that includes them, which flatters them by about 0.03 against our own model masks
(not in the vote). Here each given mask's Dice with the vote of the OTHER given masks (majority, ties count as foreground as in the t1 vote? no: > half),
cached to data/_work/dayrun/e22fix/loo.json; the fair line = its 25% quantile per dataset (loop + sealed).
usage (repo root): uv run workspaces/will/dayrun/e22/loo_line.py"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "../e1"))
import evaluate as E  # noqa: E402
from sam_checks import volume, cases  # noqa: E402
out = {}
for ds in ("vesicle", "placenta"):
    for c in cases(ds):
        img, M = volume(c, ds); g = {k: m > 0 for k, (s, m) in M.items() if s == "given"}; ks = list(g); S = np.sum([g[k] for k in ks], 0)
        z = np.load(f"{E.OW}/t1/cache/{c}.npz"); sh = tuple(z["shape"]); vote = np.unpackbits(z["vote"], axis=-1)[..., : sh[-1]] > 0
        n = len(ks); full_thr = None
        for k in ks:
            v = (S - g[k]) * 2 > (n - 1)   # strict majority of the others
            out[k] = dict(ds=ds, loo=float(2 * (g[k] & v).sum() / max(g[k].sum() + v.sum(), 1)), full=float(2 * (g[k] & vote).sum() / max(g[k].sum() + vote.sum(), 1)))
        print(c, flush=True)
os.makedirs(f"{E.DW}/e22fix", exist_ok=True); json.dump(out, open(f"{E.DW}/e22fix/loo.json", "w"))
import pandas as pd
D = pd.DataFrame(out).T
for ds, d in D.groupby("ds"):
    print(ds, "line with own vote", round(d.full.astype(float).quantile(.25), 3), "leave-one-out", round(d.loo.astype(float).quantile(.25), 3), "median shift", round((d.full.astype(float) - d.loo.astype(float)).median(), 3))
