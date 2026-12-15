"""Pseudo-truth construction without ground truth, and the subset/superset structure of the real candidates."""
import numpy as np
import scipy.ndimage as ndi


def structure(C):
    """Containment structure of the 8 candidates. Uses only the masks, never names."""
    n = len(C)
    cont = np.zeros((n, n), bool)  # cont[i, j]: candidate i contains candidate j
    for i in range(n):
        for j in range(n):
            if i != j:
                cont[i, j] = not (C[j] & ~C[i]).any()
    ncont = cont.sum(1)
    sup = [int(x) for x in np.argsort(-ncont, kind="stable")[:2]]
    subs = [j for j in range(n) if j not in sup and cont[sup[0], j] and cont[sup[1], j]]
    lone = []
    for c in C:
        lab, _ = ndi.label(c)
        sz = np.bincount(lab.ravel())[1:]
        lone.append(int(sz[sz <= 3].sum()))
    rest = [j for j in range(n) if j not in sup and j not in subs]
    role = ["other"] * n
    for j in sup:
        role[j] = "superset"
    for j in subs:
        role[j] = "subset"
    # the two candidates with the most lone voxels among the rest are the speckled ones
    for j in sorted(rest, key=lambda j: -lone[j])[:2]:
        role[j] = "speckle"
    return dict(cont=cont, ncont=ncont, sup=sup, subs=subs, lone=lone, role=role)


def pseudo_truth(C, kind="bounds", st=None):
    """kind='bounds': L = union of subset candidates (all marked voxels are inside the truth if subsets only remove),
    U = intersection of the two supersets (contains the truth if supersets only add). Truth must lie in [L, U];
    inside the band U \\ L, use the half vote (>= 4 of 8).
    kind='maj5': plain strict majority vote (>= 5 of 8), no structure used.
    kind='maj4': half vote (>= 4 of 8)."""
    vote = np.sum(C, 0)
    if kind == "maj5":
        return vote >= 5
    if kind == "maj4":
        return vote >= 4
    if st is None:
        st = structure(C)
    L = np.any([C[j] for j in st["subs"]], 0) if st["subs"] else np.zeros_like(C[0])
    U = C[st["sup"][0]] & C[st["sup"][1]]
    return L | (U & (vote >= 4))
