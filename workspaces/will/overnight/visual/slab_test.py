# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-image", "tifffile"]
# ///
"""Visual loop round 1 idea, tested on folds 3-4 only (the loop looked at folds 0-2): the lamella (class 2) is a slab between
two straight trench walls, so its left and right edges should be straight lines and nothing of class 2 should lie outside
them. One mask. Compared with shape_frag (the current best one-mask check) for spotting the worst quarter."""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.join(HERE, "..", "design"))
from build_tables import lamella_case, FOLD  # noqa
import techniques as T  # noqa
from compare import auroc  # noqa


def slab(m):
    f = m == 2
    rows = np.flatnonzero(f.sum(1) > 3)
    if len(rows) < 10: return -1.0, 0.0
    L = np.array([np.flatnonzero(f[r])[0] for r in rows]); R = np.array([np.flatnonzero(f[r])[-1] for r in rows])
    w = np.median(R - L) + 1
    res = []
    for x in (L, R):
        p = np.polyfit(rows, x, 1); res.append(np.abs(x - np.polyval(p, rows)))
    edge = float(np.mean(np.concatenate(res)) / w)
    # class-2 pixels outside the column between the fitted walls
    pl, pr = np.polyfit(rows, L, 1), np.polyfit(rows, R, 1)
    yy, xx = np.nonzero(f)
    out = ((xx < np.polyval(pl, yy) - 0.05 * w) | (xx > np.polyval(pr, yy) + 0.05 * w)).mean()
    return -edge, -float(out)


rows = []
for i in sorted(FOLD):
    if FOLD[i] < 3: continue
    img, masks, truth, *_ = lamella_case(i)
    for m in masks:
        e, o = slab(m["m"])
        rows.append(dict(case=i, mask_id=m["mask_id"], q=1 - (m["m"] != truth).mean(), slab_edge=e, slab_out=o,
                         frag=T.shape_frag(img, m["m"], None, fg=[1, 2, 3, 4])["value"]))
d = pd.DataFrame(rows); bad = d.q < d.q.quantile(.25)
for c in ("slab_edge", "slab_out", "frag"):
    print(c, "AUROC worst quarter", round(auroc(d[c], bad), 3))
z = lambda x: (x - x.median()) / (x.quantile(.75) - x.quantile(.25) + 1e-9)
print("frag + slab_edge", round(auroc(z(d.frag) + z(d.slab_edge), bad), 3), " n masks", len(d), "images", d.case.nunique())
