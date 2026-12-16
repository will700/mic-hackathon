# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-image", "tifffile"]
# ///
"""Visual round 3 ideas, tested on vesicle loop volumes in folds 3-4 (the loop looked at folds 0-2), our track 1 masks without
the broken 2D-three-directions model. One mask each.
  size_out: share of the mask's pieces whose size lies outside the normal range (5th to 95th percentile of piece sizes in all
            masks of folds 0-2: label-free)
  frame:    share of the mask's voxels in the outer 10 px frame of each slice, against the frame's share of the image
Compared with shape_frag for spotting the worst quarter (by Dice against the vote)."""
import os, sys, zlib
import numpy as np, pandas as pd, scipy.ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.join(HERE, "..", "design"))
import build_tables as B, techniques as T  # noqa
from compare import auroc  # noqa
M = pd.read_csv(os.path.join(HERE, "..", "design", "masks.csv.gz"))
M = M[M.case.str.startswith("CryoET") & M.true_quality.notna() & (M.recipe != "u2d_3dir")]
fold = {c: zlib.crc32(c.encode()) % 5 for c in M.case.unique()}


def pieces(m):
    lab, n = ndi.label(m > 0); return np.bincount(lab.ravel())[1:]


look = [c for c in fold if fold[c] <= 2][:8]; sizes = []
for c in look:
    _, masks, *_ = B.vol_case(c)
    for x in masks:
        if x["recipe"] != "u2d_3dir": sizes.append(pieces(x["m"]))
sizes = np.concatenate(sizes); lo, hi = np.percentile(sizes, [5, 95]); print("normal piece size", lo, hi)
rows = []
for c in [c for c in fold if fold[c] >= 3]:
    img, masks, truth, *_ = B.vol_case(c)
    for x in masks:
        if x["recipe"] == "u2d_3dir": continue
        m = x["m"]; p = pieces(m)
        fr = np.zeros(m.shape[1:], bool); fr[:10] = fr[-10:] = True; fr[:, :10] = fr[:, -10:] = True
        rows.append(dict(case=c, q=2 * ((m > 0) & (truth > 0)).sum() / ((m > 0).sum() + (truth > 0).sum()),
                         size_out=-float(((p < lo) | (p > hi)).sum() / max(len(p), 1)), frame=-float((m[:, fr] > 0).mean() / max((m > 0).mean(), 1e-9)),
                         frag=T.shape_frag(None, m, None, fg=[1])["value"]))
d = pd.DataFrame(rows); bad = d.q < d.q.quantile(.25)
z = lambda s: (s - s.median()) / (s.quantile(.75) - s.quantile(.25) + 1e-9)
print({k: round(auroc(d[k], bad), 3) for k in ("size_out", "frame", "frag")}, "frag+size_out", round(auroc(z(d.frag) + z(d.size_out), bad), 3),
      "frag+frame", round(auroc(z(d.frag) + z(d.frame), bad), 3), "masks", len(d), "volumes", d.case.nunique())
