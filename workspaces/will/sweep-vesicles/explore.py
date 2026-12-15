# /// script
# dependencies = ["numpy", "scipy", "tifffile"]
# ///
"""Structure of the 8 candidates in the 42 unlabelled cases: containment, bounds, speckle."""
import json
import numpy as np, scipy.ndimage as ndi
from multiprocessing import Pool
from common import cases, load_candidates, CACHE


def one(case):
    C = load_candidates(case)
    n = len(C)
    vol = [int(c.sum()) for c in C]
    cont = np.zeros((n, n), bool)  # cont[i,j]: i contains j
    for i in range(n):
        for j in range(n):
            if i != j:
                cont[i, j] = not (C[j] & ~C[i]).any()
    ncont = cont.sum(1)
    lone = []
    for c in C:
        lab, k = ndi.label(c)
        sz = np.bincount(lab.ravel())[1:]
        lone.append(int(sz[sz <= 3].sum()))
    sup = [int(x) for x in np.argsort(-ncont)[:2]]
    subs = [j for j in range(n) if cont[sup[0], j] and cont[sup[1], j]]
    speck = [j for j in range(n) if lone[j] > 100]
    L = np.any([C[j] for j in subs], 0)
    U = C[sup[0]] & C[sup[1]]
    vote = np.sum(C, 0)
    res = dict(case=case, Z=C[0].shape[0], vol=vol, ncont=ncont.tolist(), lone=lone, subs=subs, sup=sup,
               speck=speck, L=int(L.sum()), U=int(U.sum()), LinU=bool(not (L & ~U).any()))
    for k in range(1, 9):
        res[f"v>={k}"] = int((vote >= k).sum())
    for k in (4, 5):
        M = vote >= k
        res[f"maj{k}_minus_U"] = int((M & ~U).sum())
        res[f"L_minus_maj{k}"] = int((L & ~M).sum())
    # speckle candidates relative to bounds
    for j in speck:
        res[f"speck{j}_outU"] = int((C[j] & ~U).sum())
        res[f"speck{j}_missL"] = int((L & ~C[j]).sum())
    return res


if __name__ == "__main__":
    with Pool(42) as p:
        R = p.map(one, cases())
    json.dump(R, open(f"{CACHE}/structure.json", "w"), indent=1)
    for r in R[:6]:
        print(r)
    print("cases", len(R))
    print("L subset U in", sum(r["LinU"] for r in R))
    print("ncont patterns", sorted(set(tuple(sorted(r["ncont"], reverse=True)) for r in R)))
    print("n subs", [len(r["subs"]) for r in R])
    print("n speck", [len(r["speck"]) for r in R])
    print("speck overlap with subs/sup", [sorted(set(r["speck"]) & set(r["subs"] + r["sup"])) for r in R])
    print("U/L ratio", np.round([r["U"] / max(r["L"], 1) for r in R], 3))
