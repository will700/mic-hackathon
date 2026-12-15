# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy"]
# ///
"""Characterise how the REAL candidates differ from a vote-based pseudo-truth (no ground truth used).

For each case: vote histogram; for each candidate: missed / added fraction vs pseudo-truth (vote>=K),
and for the missed and added parts: number of components, share of missed voxels within 1 voxel of the
pseudo-truth boundary (erosion-like), and 'boxiness' (component volume / bounding-box volume) of large components.
"""
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import CASES, load

K = int(sys.argv[1]) if len(sys.argv) > 1 else 3


def comp_stats(x):
    lab, n = ndi.label(x)
    if n == 0:
        return 0, np.nan, np.nan
    sizes = np.bincount(lab.ravel())[1:]
    sl = ndi.find_objects(lab)
    big = [i for i in np.argsort(-sizes)[:50] if sizes[i] >= 64]
    box = [sizes[i] / np.prod([s.stop - s.start for s in sl[i]]) for i in big]
    return n, (np.median(box) if box else np.nan), (sizes[big].sum() / sizes.sum() if big else 0)


if __name__ == "__main__":
    for case in CASES:
        img, M = load(case)
        n = len(M)
        vote = M.sum(0)
        h = np.bincount(vote.ravel(), minlength=n + 1) / vote.size
        pt = vote >= K
        edge = pt & ~ndi.binary_erosion(pt)
        near = ndi.binary_dilation(edge, iterations=1) & pt
        print(f"== {case} vote-hist {np.round(h,3).tolist()} PT(v>={K}) {pt.mean():.3f}")
        for k in range(n):
            miss = pt & ~M[k]
            add = M[k] & ~pt
            nm, bm, _ = comp_stats(miss)
            na, ba, _ = comp_stats(add)
            print(f"  c{k} frac {M[k].mean():.3f} miss {miss.sum()/pt.sum():.3f} (edge-share {(miss&near).sum()/max(miss.sum(),1):.2f},"
                  f" comps {nm}, box {bm:.2f})  add {add.sum()/max(M[k].sum(),1):.3f} (comps {na}, box {ba:.2f})")
