"""Fred's ideas from tags (16 Dec): sharper features, covariance floor, and vertical curtaining in version 5. Look half only.

Diagnosis from img_0045, img_0066, img_0052, img_0028, img_0121:
  - Version 5 blurs with sigma=3 and 8 at half res (6 and 16 full-res px), smearing bright edges into flat-black vacuum
    whose tiny Gaussian variance (cov floor 1e-3) penalises smeared pixels by 50 to 200 points each.
  - Background in FIB-SEM has vertical curtaining lines (img_0052 disputed slab: vertical anisotropy +1.27 vs vacuum +0.14)
    that isotropic m3, m8, sd cannot see.

Fixed list of 5 variants + baseline before seeing any scores (5 seeds each, half resolution, same Gaussian classifier):
  version 5                 exact baseline: sigma=(3,8), sd at 3, cov floor 1e-3, 3 features
  sharper (1,3)             sigma=(1,3), sd at 1.5, cov floor 1e-3, 3 features
  cov floor 0.05            baseline features, cov floor 0.05 * I
  sharper + floor 0.05      sigma=(1,3), sd at 1.5, cov floor 0.05 * I
  v5 + curtaining           baseline features + 4th feature: vertical-vs-horizontal bandpass log energy ratio
  sharper + floor + curt    all three together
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


def build_features(img):
    # Baseline features
    m3 = ndi.gaussian_filter(img, 3)
    sd3 = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 3) - m3 * m3, 0))
    m8 = ndi.gaussian_filter(img, 8)
    F_base = np.stack([m3, m8, np.log(sd3 + 1e-3)], -1)

    # Sharper features: less blur across sharp vacuum/lamella boundaries
    m1 = ndi.gaussian_filter(img, 1)
    m15 = ndi.gaussian_filter(img, 1.5)
    sd15 = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 1.5) - m15 * m15, 0))
    F_sharp = np.stack([m1, m3, np.log(sd15 + 1e-3)], -1)

    # Vertical curtaining anisotropy (half res: vertical streaks vary in x, smooth in y)
    vband = ndi.gaussian_filter(img, (4.0, 0.7)) - ndi.gaussian_filter(img, (4.0, 3.0))
    hband = ndi.gaussian_filter(img, (0.7, 4.0)) - ndi.gaussian_filter(img, (3.0, 4.0))
    ve = np.log(ndi.gaussian_filter(vband * vband, 4.0) + 1e-8)
    he = np.log(ndi.gaussian_filter(hband * hband, 4.0) + 1e-8)
    aniso = (ve - he)[..., None]

    def norm(X):
        X = X.reshape(-1, X.shape[-1])
        return (X - X.mean(0)) / (X.std(0) + 1e-6)

    return {
        "version 5": (norm(F_base), 1e-3),
        "sharper (1,3)": (norm(F_sharp), 1e-3),
        "cov floor 0.05": (norm(F_base), 0.05),
        "sharper + floor 0.05": (norm(F_sharp), 0.05),
        "v5 + curtaining": (norm(np.concatenate([F_base, aniso], -1)), 1e-3),
        "sharper + floor + curt": (norm(np.concatenate([F_sharp, aniso], -1)), 0.05),
    }


def score_variant(F, floor, L, where, bd, seed):
    rng = np.random.default_rng(seed)
    d_dim = F.shape[1]
    ll = np.full((len(F), 5), -1e9)
    for k, p in enumerate(where):
        if len(p) < 20:
            continue
        Z = F[rng.choice(p, min(4000, len(p)), replace=False)]
        C = np.atleast_2d(np.cov(Z.T)) + floor * np.eye(d_dim)
        d = F - Z.mean(0)
        ll[:, k] = -0.5 * (np.einsum("ij,ij->i", d @ np.linalg.inv(C), d) + np.linalg.slogdet(C)[1])
    lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
    idx = np.arange(len(L))
    return [float(lp[idx, L[:, a]].sum() - bd[a]) for a in range(L.shape[1])]


def measure(i):
    img = J._prep_image(v.read(v.rows[i]["image"]), 2)
    names = [v.key[i][s] for s in Q.slots(i)]
    ms = [J._prep_mask(v.read(v.rows[i][f"label_{s}"]), 2, False) for s in Q.slots(i)]
    bd = [float(((m != np.roll(m, 1, 0)) | (m != np.roll(m, 1, 1))).sum()) for m in ms]
    L = np.stack([m.ravel() for m in ms], 1).astype(int)
    agree = (L == L[:, :1]).all(1)
    where = [np.flatnonzero(agree & (L[:, 0] == k)) for k in range(5)]
    variants = build_features(img)
    rec = []
    for seed in SEEDS:
        res = {vn: score_variant(F, fl, L, where, bd, seed) for vn, (F, fl) in variants.items()}
        for a, mk in enumerate(names):
            rec.append(dict(image=i, mask=mk, seed=seed, **{vn: res[vn][a] for vn in variants}))
    return rec


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as p:
        t = pd.DataFrame([r for x in p.map(measure, LOOK) for r in x])
    t.to_csv("features_scores_look.csv", index=False)
    names = list(t.columns[3:])
    grid = lambda n, s: t[t.seed == s].pivot(index="image", columns="mask", values=n).loc[LOOK, v.MAKERS].to_numpy()
    assert np.allclose(grid("version 5", 0), v.MEASURES[v.JUDGE][v.IS_LOOK], rtol=1e-5), "not version 5"

    seq = np.array([v.SEQ[i] for i in LOOK])
    b16 = np.array([v.BITS[v.SEQ[i]] == 16 for i in LOOK])
    bad = v.MEASURES["lamella in one piece"][v.IS_LOOK] < 0
    bad[bad.all(1)] = False
    fair = lambda c: pd.Series(c).groupby(seq).mean().mean()

    out = []
    for rule in (False, True):
        base = None
        for n in names:
            C = []
            for s in SEEDS:
                x = np.where(bad, -np.inf, grid(n, s)) if rule else grid(n, s)
                top = x == x.max(1, keepdims=True)
                C.append(top[:, 0] / top.sum(1))
            if base is None:
                base = C[0]
            f = np.flatnonzero(C[0] > base)
            b = np.flatnonzero(C[0] < base)
            out.append(dict(
                one_piece=rule, version=n, right=C[0].sum(), fairer=fair(C[0]), r16=C[0][b16].sum(),
                right_5s=np.mean([c.sum() for c in C]), fairer_5s=np.mean([fair(c) for c in C]),
                fixed=" ".join(f"{LOOK[j]}/{seq[j]}" for j in f),
                broken=" ".join(f"{LOOK[j]}/{seq[j]}" for j in b),
            ))
    pd.set_option("display.width", 300, "display.max_colwidth", 200)
    print(pd.DataFrame(out).round(3).to_string(index=False))
