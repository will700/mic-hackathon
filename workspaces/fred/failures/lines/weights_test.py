"""Fred's idea, third form (16 Dec): judge version 5, but pixels where the border is too faint to see count less. Look half only.

Version 5 = sum over pixels of log p(label | pixel) minus the number of border pixels. Here both parts are multiplied by a weight per pixel.
The weights are the same for all four masks of an image and use no answer. Pt sides = where the four masks differ only between Pt and background, plus 2 px.
Seen = brightness change near the pixel / a clear border's (90th percentile where all four masks agree on a border), at most 1. Half resolution, like the judge.
List fixed before any score was seen:
  sides x0.5, x0.25, x0    Pt sides count half, a quarter, not at all
  sides by seen            Pt sides count by how visible the edge is
  all by seen              the same wherever any masks differ, any material
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import viewer as v
import seeds as Q
J, SEEDS = Q.J, range(5)
LOOK = [i for n, i in enumerate(v.DEV) if v.IS_LOOK[n]]


def weights(img, ms):
    L = np.stack(ms)
    differ = (L != L[0]).any(0)
    sides = ndi.binary_dilation(differ & (L <= 1).all(0), iterations=2)
    g = ndi.gaussian_gradient_magnitude(img, 1.5)
    edge = [(m != np.roll(m, 1, 0)) | (m != np.roll(m, 1, 1)) for m in ms]
    sure = np.all(edge, axis=0)
    ref = np.percentile(g[sure], 90) if sure.sum() > 50 else np.percentile(g, 99)
    seen = np.clip(ndi.maximum_filter(g, 5) / ref, 0, 1)
    one = np.ones(img.shape)
    return {"version 5": one, **{f"sides x{w}": np.where(sides, w, 1) for w in (0.5, 0.25, 0)}, "sides by seen": np.where(sides, seen, 1),
            "all by seen": np.where(ndi.binary_dilation(differ, iterations=2), seen, 1)}, edge, sides


def measure(i):
    img = J._prep_image(v.read(v.rows[i]["image"]), 2)
    names = [v.key[i][s] for s in Q.slots(i)]
    ms = [J._prep_mask(v.read(v.rows[i][f"label_{s}"]), 2, False) for s in Q.slots(i)]
    W, edge, sides = weights(img, ms)
    m3 = ndi.gaussian_filter(img, 3)
    sd = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 3) - m3 * m3, 0))
    F = np.stack([m3, ndi.gaussian_filter(img, 8), np.log(sd + 1e-3)], -1).reshape(-1, 3)
    F = (F - F.mean(0)) / (F.std(0) + 1e-6)
    L = np.stack([m.ravel() for m in ms], 1).astype(int)
    agree = (L == L[:, :1]).all(1)
    where, rec = [np.flatnonzero(agree & (L[:, 0] == k)) for k in range(5)], []
    for seed in SEEDS:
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
            px = lp[np.arange(len(L)), L[:, a]].reshape(img.shape) - edge[a]
            rec.append(dict(image=i, mask=k, seed=seed, sides_px=int(sides.sum()), **{n: float((px * w).sum()) for n, w in W.items()}))
    return rec


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as p:
        t = pd.DataFrame([r for x in p.map(measure, LOOK) for r in x])
    t.to_csv("weights_scores_look.csv", index=False)
    names = list(t.columns[4:])
    s0 = t[t.seed == 0].pivot(index="image", columns="mask", values="version 5").loc[LOOK, v.MAKERS].to_numpy()
    assert np.allclose(s0, v.MEASURES[v.JUDGE][v.IS_LOOK], rtol=1e-5), "not version 5"
    seq, b16 = np.array([v.SEQ[i] for i in LOOK]), np.array([v.BITS[v.SEQ[i]] == 16 for i in LOOK])
    bad = v.MEASURES["lamella in one piece"][v.IS_LOOK] < 0
    bad[bad.all(1)] = False
    fair = lambda c: pd.Series(c).groupby(seq).mean().mean()
    out, base = [], {}
    for rule in (False, True):
        for n in names:
            C = []
            for seed in SEEDS:
                s = t[t.seed == seed].pivot(index="image", columns="mask", values=n).loc[LOOK, v.MAKERS].to_numpy()
                s = np.where(bad, -np.inf, s) if rule else s
                top = s == s.max(1, keepdims=True)
                C.append(top[:, 0] / top.sum(1))
            base.setdefault(rule, C[0])
            f, b = np.flatnonzero(C[0] > base[rule]), np.flatnonzero(C[0] < base[rule])
            out.append(dict(one_piece=rule, version=n, right=C[0].sum(), fairer=fair(C[0]), r16=C[0][b16].sum(), right_5seeds=np.mean([c.sum() for c in C]), fairer_5seeds=np.mean([fair(c) for c in C]),
                            fixed=" ".join(f"{LOOK[j]}/{seq[j]}" for j in f), broken=" ".join(f"{LOOK[j]}/{seq[j]}" for j in b)))
    pd.set_option("display.width", 300, "display.max_colwidth", 200)
    print(pd.DataFrame(out).round(3).to_string(index=False))
    print(t[(t.seed == 0) & (t.image == "img_0121")].set_index("mask")[["sides_px"] + names].loc[v.MAKERS].round(0).T.to_string())
