# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-image", "tifffile"]
# ///
"""Idea 3 (per-object physics) aimed at visual round 3's miss: rings drawn on larger organelles. One mask: share of the mask's
voxels in pieces larger than the 99th percentile of piece size in the masks of folds 0-2 (label-free upper range). Tested on vesicle
loop volumes in folds 3-4, our masks without the broken 2D-three-directions model, with and without shape_frag."""
import os, sys, zlib
import numpy as np, pandas as pd, scipy.ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.join(HERE, "..", "design"))
import build_tables as B, techniques as T  # noqa
from compare import auroc  # noqa
cs = sorted(c for c, v in B.T1.items() if v["dataset"] == "ves" and v["part"] == "loop"); fold = {c: zlib.crc32(c.encode()) % 5 for c in cs}
def pieces(m): lab, n = ndi.label(m > 0); return lab, np.bincount(lab.ravel())[1:]
sz = []
for c in [c for c in cs if fold[c] <= 2][:10]:
    _, masks, *_ = B.vol_case(c)
    for x in masks:
        if x["recipe"] != "u2d_3dir": sz.append(pieces(x["m"])[1])
hi = np.percentile(np.concatenate(sz), 99); print("big piece above", hi, "voxels")
rows = []
for c in [c for c in cs if fold[c] >= 3]:
    img, masks, truth, *_ = B.vol_case(c)
    for x in masks:
        if x["recipe"] == "u2d_3dir": continue
        m = x["m"] > 0; lab, s = pieces(m); big = np.flatnonzero(s > hi) + 1
        rows.append(dict(case=c, q=2 * (m & (truth > 0)).sum() / (m.sum() + (truth > 0).sum()), big=-float(np.isin(lab, big).sum() / max(m.sum(), 1)),
                         frag=T.shape_frag(None, x["m"], None, fg=[1])["value"]))
d = pd.DataFrame(rows); bad = d.q < d.q.quantile(.25); z = lambda s: (s - s.median()) / (s.quantile(.75) - s.quantile(.25) + 1e-9)
print({k: round(auroc(d[k], bad), 3) for k in ("big", "frag")}, "frag+big", round(auroc(z(d.frag) + z(d.big), bad), 3), "masks", len(d), "volumes", d.case.nunique())
