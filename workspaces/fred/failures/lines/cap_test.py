"""From img_0121 (16 Dec): a few pixels on sharp edges decide the pick, because one mixed pixel can cost version 5 over 30 points. Look half only.

Version 5 with one change, list fixed before any score was seen (none uses the answer, and all four masks are treated the same):
  cap 10, cap 5, cap 3   no pixel can cost more than this many points (log p is cut off there)
  no hairlines           disputed strips thinner than 3 px (half resolution) do not count, neither fit nor border
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).resolve().parent))
import weights_test as T
v, J, Q, LOOK = T.v, T.J, T.Q, T.LOOK


def measure(i):
    img = J._prep_image(v.read(v.rows[i]["image"]), 2)
    names = [v.key[i][s] for s in Q.slots(i)]
    ms = [J._prep_mask(v.read(v.rows[i][f"label_{s}"]), 2, False) for s in Q.slots(i)]
    edge = [((m != np.roll(m, 1, 0)) | (m != np.roll(m, 1, 1))).astype(float) for m in ms]
    m3 = ndi.gaussian_filter(img, 3)
    sd = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 3) - m3 * m3, 0))
    F = np.stack([m3, ndi.gaussian_filter(img, 8), np.log(sd + 1e-3)], -1).reshape(-1, 3)
    F = (F - F.mean(0)) / (F.std(0) + 1e-6)
    L = np.stack([m.ravel() for m in ms], 1).astype(int)
    agree = (L == L[:, :1]).all(1)
    differ = ~agree.reshape(img.shape)
    keep = ~differ | ndi.binary_opening(differ, np.ones((3, 3)))
    where, rec = [np.flatnonzero(agree & (L[:, 0] == k)) for k in range(5)], []
    for seed in range(5):
        rng, ll = np.random.default_rng(seed), np.full((len(F), 5), -1e9)
        for k, p in enumerate(where):
            if len(p) < 20:
                continue
            Z = F[rng.choice(p, min(4000, len(p)), replace=False)]
            C = np.cov(Z.T) + 1e-3 * np.eye(3)
            d = F - Z.mean(0)
            ll[:, k] = -0.5 * (np.einsum("ij,ij->i", d @ np.linalg.inv(C), d) + np.linalg.slogdet(C)[1])
        lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
        for a, k in enumerate(names):
            px = lp[np.arange(len(L)), L[:, a]].reshape(img.shape)
            rec.append(dict(image=i, mask=k, seed=seed, **{"version 5": px.sum() - edge[a].sum()}, **{f"cap {c}": np.maximum(px, -c).sum() - edge[a].sum() for c in (10, 5, 3)},
                            **{"no hairlines": ((px - edge[a]) * keep).sum()}))
    return rec


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as p:
        t = pd.DataFrame([r for x in p.map(measure, LOOK) for r in x])
    t.to_csv("cap_scores_look.csv", index=False)
    names = list(t.columns[3:])
    grid = lambda n, s: t[t.seed == s].pivot(index="image", columns="mask", values=n).loc[LOOK, v.MAKERS].to_numpy()
    assert np.allclose(grid("version 5", 0), v.MEASURES[v.JUDGE][v.IS_LOOK], rtol=1e-5), "not version 5"
    seq, b16 = np.array([v.SEQ[i] for i in LOOK]), np.array([v.BITS[v.SEQ[i]] == 16 for i in LOOK])
    bad = v.MEASURES["lamella in one piece"][v.IS_LOOK] < 0
    bad[bad.all(1)] = False
    fair = lambda c: pd.Series(c).groupby(seq).mean().mean()
    for rule in (False, True):
        print("\nwith the one piece rule" if rule else "alone")
        for n in names:
            C = []
            for s in range(5):
                x = np.where(bad, -np.inf, grid(n, s)) if rule else grid(n, s)
                top = x == x.max(1, keepdims=True)
                C.append(top[:, 0] / top.sum(1))
            base = C[0] if n == "version 5" else base
            say = lambda q: " ".join(f"{LOOK[j][4:]}/{seq[j]}" for j in np.flatnonzero(q))
            print(f"{n:13} right {C[0].sum():.0f}, fairer {fair(C[0]):.3f}, 16 bit {C[0][b16].sum():.0f} of {b16.sum()}; 5 seeds {np.mean([c.sum() for c in C]):.1f}, {np.mean([fair(c) for c in C]):.3f} | fixed {say(C[0] > base)} | broken {say(C[0] < base)}")
    print(t[(t.seed == 0) & (t.image == "img_0121")].set_index("mask")[names].loc[v.MAKERS].round(0).T.to_string())
