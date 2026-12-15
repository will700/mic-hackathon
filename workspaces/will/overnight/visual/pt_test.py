# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-image", "tifffile"]
# ///
"""Visual loop round 2 idea, tested on folds 3-4: the Pt layer (class 1) should run across the full width of the lamella
(class 2). pt_cover = share of the lamella's columns that hold any Pt. One mask. Spot the worst quarter (all classes) and
the worst quarter for Pt alone (wrong pixels involving class 1)."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.join(HERE, "..", "design"))
from build_tables import lamella_case, FOLD  # noqa
import techniques as T  # noqa
from compare import auroc  # noqa

rows = []
for i in sorted(FOLD):
    if FOLD[i] < 3: continue
    img, masks, truth, *_ = lamella_case(i)
    for m in masks:
        x = m["m"]; cols = np.flatnonzero((x == 2).sum(0) > 3)
        cover = (x[:, cols[0]:cols[-1] + 1] == 1).any(0).mean() if len(cols) else 0.0
        ptw = (((x == 1) != (truth == 1))).mean()
        rows.append(dict(case=i, q=1 - (x != truth).mean(), pt_wrong=ptw, cover=cover, frag=T.shape_frag(img, x, None, fg=[1, 2, 3, 4])["value"]))
d = pd.DataFrame(rows)
z = lambda s: (s - s.median()) / (s.quantile(.75) - s.quantile(.25) + 1e-9)
for target, bad in (("all classes", d.q < d.q.quantile(.25)), ("Pt only", d.pt_wrong > d.pt_wrong.quantile(.75))):
    print(target, {c: round(auroc(v, bad), 3) for c, v in (("pt_cover", d.cover), ("frag", d.frag), ("frag+cover", z(d.frag) + z(d.cover)))})
print("masks", len(d), "images", d.case.nunique(), "median cover", d.cover.median())
