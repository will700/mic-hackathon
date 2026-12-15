# /// script
# dependencies = ["numpy", "scipy", "tifffile"]
# ///
"""What does the real damage look like, relative to the bounds pseudo-truth? (descriptive; informs the synthetic menu)"""
import json
import numpy as np, scipy.ndimage as ndi
from multiprocessing import Pool
from common import cases, load_candidates, load_image
from pseudo import pseudo_truth, structure

S26 = np.ones((3, 3, 3), bool)


def one(case):
    C = load_candidates(case)
    st = structure(C)
    PT = pseudo_truth(C, "bounds", st)
    lab, n = ndi.label(PT, S26)
    sizes = np.bincount(lab.ravel())
    d_out = ndi.distance_transform_edt(~PT)  # distance from PT for extra voxels
    I = load_image(case)
    I = (I - I.mean()) / I.std()
    out = []
    for j, c in enumerate(C):
        miss = PT & ~c
        extra = c & ~PT
        r = dict(case=case, role=st["role"][j], dice=2 * (c & PT).sum() / (c.sum() + PT.sum()),
                 miss=int(miss.sum()), extra=int(extra.sum()))
        if miss.sum():
            # fraction of missing voxels belonging to PT components that are >90% missing
            cm = np.bincount(lab[miss], minlength=n + 1)
            whole = cm > 0.9 * sizes
            whole[0] = False
            r["miss_wholecomp"] = float(cm[whole].sum() / miss.sum())
            r["miss_comps_touched"] = int((cm[1:] > 0).sum())
            r["n_comp_pt"] = int(n)
            # are missing voxels at the boundary of PT (erosion-like)? share with a kept PT neighbour
            kept = PT & c
            r["miss_adj_kept"] = float((ndi.binary_dilation(kept, S26) & miss).sum() / miss.sum())
            r["I_miss"] = float(I[miss].mean())
        if extra.sum():
            de = d_out[extra]
            r["extra_d1"] = float((de <= 1).mean())
            r["extra_d_gt3"] = float((de > 3).mean())
            r["extra_med_d"] = float(np.median(de))
            el, en = ndi.label(extra, S26)
            r["extra_ncomp"] = int(en)
            r["I_extra"] = float(I[extra].mean())
        r["I_pt"] = float(I[PT].mean())
        out.append(r)
    return out


if __name__ == "__main__":
    with Pool(42) as p:
        R = sum(p.map(one, cases()), [])
    import collections
    by = collections.defaultdict(list)
    for r in R:
        by[r["role"]].append(r)
    for role, rs in by.items():
        print(f"== {role} n={len(rs)}")
        keys = sorted(set(k for r in rs for k in r if k not in ("case", "role")))
        for k in keys:
            v = [r[k] for r in rs if k in r]
            print(f"  {k:20s} median {np.median(v):10.3f}  p10 {np.percentile(v,10):10.3f} p90 {np.percentile(v,90):10.3f}")
