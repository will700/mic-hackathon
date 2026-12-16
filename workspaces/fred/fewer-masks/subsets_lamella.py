"""Fewer masks, lamella, look half only (Fred's split, n = 65). Groups of 2, 3, 4 masks that contain the proofread one.
  agreement        mean share of pixels equal to each other mask in the group (half size)
  v5 refit         judge version 5's image fit, refitted on pixels where only the masks in the group agree (seed 0)
  v5 fit on all 4  version 5 as it is (fitted on all four), only the group compared: shows how much the fit leans on masks not in the group
Score: proofread first (ties shared), per image and per milling sequence.
"""
import sys, itertools
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
FAIL = Path(r"C:/Users/Fred/mic-hackathon-smallest-set/workspaces/fred/failures")
sys.path.insert(0, str(FAIL)); sys.path.insert(0, str(FAIL / "lines"))
import viewer as v, seeds as Q
J = Q.J
LOOK = [i for n, i in enumerate(v.DEV) if v.IS_LOOK[n]]


def v5(img, ms):
    from scipy import ndimage as ndi
    m3 = ndi.gaussian_filter(img, 3)
    sd = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 3) - m3 * m3, 0))
    F = np.stack([m3, ndi.gaussian_filter(img, 8), np.log(sd + 1e-3)], -1).reshape(-1, 3)
    F = (F - F.mean(0)) / (F.std(0) + 1e-6)
    L = np.stack([m.ravel() for m in ms], 1).astype(int)
    agree = (L == L[:, :1]).all(1)
    rng, ll = np.random.default_rng(0), np.full((len(F), 5), -1e9)
    for k in range(5):
        p = np.flatnonzero(agree & (L[:, 0] == k))
        if len(p) < 20:
            continue
        Z = F[rng.choice(p, min(4000, len(p)), replace=False)]
        C = np.cov(Z.T) + 1e-3 * np.eye(3); d = F - Z.mean(0)
        ll[:, k] = -0.5 * (np.einsum("ij,ij->i", d @ np.linalg.inv(C), d) + np.linalg.slogdet(C)[1])
    lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
    edge = [(m != np.roll(m, 1, 0)) | (m != np.roll(m, 1, 1)) for m in ms]
    return np.array([(lp[np.arange(len(L)), L[:, a]].reshape(img.shape) - edge[a]).sum() for a in range(len(ms))])


def measure(i):
    img = J._prep_image(v.read(v.rows[i]["image"]), 2)
    names = [v.key[i][s] for s in Q.slots(i)]
    ms = dict(zip(names, [J._prep_mask(v.read(v.rows[i][f"label_{s}"]), 2, False) for s in Q.slots(i)]))
    full = dict(zip(names, v5(img, [ms[n] for n in names])))
    out = []
    others = [m for m in v.MAKERS if m != "proofread"]
    for k in (2, 3, 4):
        for rest in itertools.combinations(others, k - 1):
            S = ["proofread", *rest]
            agr = np.array([np.mean([(ms[a] == ms[b]).mean() for b in S if b != a]) for a in S])
            for n, s in (("agreement", agr), ("v5 refit", v5(img, [ms[m] for m in S])), ("v5 fit on all 4", np.array([full[m] for m in S]))):
                top = np.isclose(s, s.max(), rtol=0, atol=1e-9)
                out.append(dict(image=i, k=k, group="+".join(rest), method=n, first=top[0] / top.sum()))
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as p:
        R = pd.DataFrame([r for x in p.map(measure, LOOK) for r in x])
    R["seq"] = R.image.map(v.SEQ)
    R.to_csv(Path(__file__).with_name("subsets_lamella.csv"), index=False)
    img = R.groupby(["k", "method"])["first"].mean().unstack()
    seq = R.groupby(["k", "method", "group", "seq"])["first"].mean().groupby(["k", "method", "group"]).mean().groupby(["k", "method"]).mean().unstack()
    print(f"look half: {len(LOOK)} images, {R.seq.nunique()} sequences. Luck: k=2 50%, k=3 33%, k=4 25%")
    print("proofread first, per image:"); print((100 * img).round(1).to_string())
    print("per sequence:"); print((100 * seq).round(1).to_string())
