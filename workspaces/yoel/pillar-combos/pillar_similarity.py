# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs"]
# ///
"""Are the pillars real groups? If so, techniques in one pillar order the masks more alike than techniques from different pillars.
Lamella dev, the 3 model masks only (the corrected mask is dropped), saved scores. Each milling sequence counts once.
Run from the repo root: uv run workspaces/yoel/pillar-combos/pillar_similarity.py"""
import itertools
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from combos import DEV, CLU, MODELS, PHYS, IMG1, IMGN, S, key, load
IMG1 = [n for n in IMG1 if n != "otsu_like"]  # the same signal as even_grey (audit), it would count twice
PIL = {"agree_3models": "disagreement", **{n: "physics" for n in PHYS}, **{n: "image fit" for n in IMG1 + IMGN}}

if __name__ == "__main__":
    with ProcessPoolExecutor() as ex: X = {"agree_3models": np.array([z[1] for z in ex.map(load, DEV)])}
    for n in PHYS + IMG1 + IMGN:
        order = [np.array([key[i][s] for s in "ABCD"])[np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)] for i in DEV]
        X[n] = np.array([[S[n][i][int(np.flatnonzero(o == m)[0])] for m in MODELS] for i, o in zip(DEV, order)], float)
    N = list(PIL); c = np.array([CLU[i] for i in DEV]); w = np.array([1 / (c == k).sum() for k in c])
    def alike(a, b):  # share of mask pairs put in the same order, minus the share put in opposite order; ties count 0
        t = sum(np.sign(X[a][:, i] - X[a][:, j]) * np.sign(X[b][:, i] - X[b][:, j]) for i, j in ((0, 1), (0, 2), (1, 2))) / 3
        return (t * w).sum() / w.sum()
    assert abs(alike("fit_band10", "fit_band10") - 1) < .05
    G = np.array([[alike(a, b) for b in N] for a in N]); lab = np.array([PIL[n] for n in N]); iu = np.triu_indices(len(N), 1)
    gap = lambda l: G[iu][l[iu[0]] == l[iu[1]]].mean() - G[iu][l[iu[0]] != l[iu[1]]].mean()
    rng = np.random.default_rng(0); null = np.array([gap(rng.permutation(lab)) for _ in range(10000)])
    print(f"same pillar minus different pillar: {gap(lab):+.2f}; random groups of the same sizes {null.mean():+.2f}, as large in {(null >= gap(lab)).mean():.1%} of shuffles")
    sets = {"disagreement": ["agree_3models"], "physics": PHYS, "image fit, one mask": IMG1, "image fit, needs other masks": IMGN}
    for a, b in itertools.combinations_with_replacement(sets, 2):
        v = [alike(x, y) for x in sets[a] for y in sets[b] if x != y and not (a == b and x > y)]
        if v: print(f"  {a:30s} with {b:30s} {np.mean(v):+.2f}  ({len(v)} pairs, {min(v):+.2f} to {max(v):+.2f})")
