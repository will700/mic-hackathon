"""Fred's idea: put every image on the same brightness scale before grading. Does it help spot bad masks?

Run:  python match_brightness.py       (a few minutes; 132 dev images, full resolution)

Scale: vacuum = 0, lamella = 1. Four versions of the edge grade (edge strength on a material's 1 px border, the setting
that worked best in workspaces/will/per-class):
  plain      as Will ran it (image stretched between its 1st and 99th percentile)
  median     divided by the image's typical edge strength
  consensus  vacuum = 0 and lamella = 1, from pixels where all four masks agree. Needs the other masks!
  own        the same, but from the graded mask's own labels, so it still works with one mask
Two questions:
  1. Inside one image: which of the 3 models is worst at this material?
  2. Across images: can a low grade, on its own, tell that a mask is bad? This is what a one-mask tool needs.
Also checked: the self-learned image fit (half resolution), with and without the consensus scale.
"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy import ndimage as ndi
from scipy.stats import rankdata, spearmanr

from per_class import DEV, HERE, MODELS, NAMES, ROOT, S, SEQ, features, key, read, rows

VERSIONS = ["plain", "median", "consensus", "own"]
BAD = {"Pt": 0.9, "lamella": 0.95, "vacuum": 0.95}      # what we call a bad mask: Dice below this


def self_fit(img, big):
    F = features(img.reshape(512, 2, 768, 2).mean((1, 3)))
    L = big[::2, ::2].reshape(-1, 1)
    model = S._gauss_fit(F, L, np.ones(len(L), bool), per=10 ** 9)
    lp = np.maximum(S._gauss_lp(model, F)[np.arange(len(L)), L[:, 0]], -20)
    return {k: lp[L[:, 0] == k].mean() if k in model else np.nan for k in NAMES}


def one_image(i):
    slot = {key[i][s]: s for s in "ABCD"}
    masks = {w: read(rows[i][f"label_{s}"]).astype(np.uint8) for w, s in slot.items()}
    a = read(rows[i]["image"]).astype(np.float32)
    lo, hi = np.percentile(a, [1, 99])
    img = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
    smooth = ndi.gaussian_filter(img, 1.0)              # edge strength, as in Will's per_class.py
    g = np.hypot(ndi.sobel(smooth, 0), ndi.sobel(smooth, 1))
    stack = np.stack(list(masks.values()))
    vac, lam = (stack == 4).all(0), (stack == 2).all(0)
    fallback = vac.sum() < 500
    zero = img[vac].mean() if not fallback else img[img <= np.percentile(img, 5)].mean()
    step = img[lam].mean() - zero
    out = []
    for m in MODELS:
        big = masks[m]
        own_step = img[big == 2].mean() - img[big == 4].mean()
        fit, fit_scaled = self_fit(img, big), self_fit((img - zero) / step, big)
        for k in (1, 2, 3, 4):
            own = big == k
            border = (own ^ ndi.binary_erosion(own)) | (ndi.binary_dilation(own) & ~own)
            e = g[border].mean() if border.sum() >= 20 else np.nan
            out.append(dict(image=i, sequence=SEQ[i], model=m, material=NAMES[k], plain=e, median=e / np.median(g), consensus=e / step,
                            own=e / own_step, fit=fit[k], fit_consensus=fit_scaled[k], step=step, own_step=own_step, fallback=fallback))
    return out


def auc(score, bad):
    """Chance that a random good mask gets a higher grade than a random bad one. 0.5 = luck, 1 = perfect."""
    r = rankdata(score)
    n, b = (~bad).sum(), bad.sum()
    return (r[~bad].sum() - n * (n + 1) / 2) / (n * b) if n and b else np.nan


if __name__ == "__main__":
    start = time.time()
    with ProcessPoolExecutor(3) as pool:
        t = pd.DataFrame([r for out in pool.map(one_image, DEV) for r in out])
    dice = pd.read_csv(HERE / "per_class.csv")[["image", "model", "material", "dice", "truth_px"]]
    t = t.merge(dice, on=["image", "model", "material"])
    t.to_csv(HERE / "match_brightness.csv", index=False, float_format="%.6g")
    print(f"{time.time() - start:.0f} s. Consensus vacuum too small in {t[t.fallback].image.nunique()} images")
    s = t.drop_duplicates("image")["step"]
    print(f"vacuum-to-lamella step: median {s.median():.2f}, from {s.min():.2f} to {s.max():.2f}; own-mask step from {t.own_step.min():.2f} to {t.own_step.max():.2f}")

    will = pd.read_csv(ROOT / "workspaces/will/per-class/per_image.csv")
    w = will.melt(["image", "material"], [f"edges_w1_none_{m}" for m in MODELS], "model", "will")
    w["model"] = w["model"].str[-7:]
    c = t.merge(w, on=["image", "material", "model"]).dropna(subset=["plain", "will"])
    print(f"check against Will's edge grades: {len(c)} masks, biggest difference {np.abs(c.plain - c.will).max():.5f}")

    rng = np.random.default_rng(0)
    seqs = np.array(sorted(t["sequence"].unique()))
    draws = [rng.choice(seqs, len(seqs)) for _ in range(1000)]
    result = []
    print("\n1. INSIDE ONE IMAGE: how often the grade flags the worst model (luck 33%)")
    for k in ["Pt", "lamella", "cracks", "vacuum"]:
        d = t[t.material == k]
        D = d.pivot(index="image", columns="model", values="dice")
        D = D[(D.max(axis=1) - D.min(axis=1) > 0.001) & D.notna().all(axis=1)]
        worst = np.isclose(D, D.min(axis=1).to_numpy()[:, None])
        line = [f"always model_2 {worst[:, 1].mean():.0%}"]
        flags = {}
        for v in VERSIONS + ["fit", "fit_consensus"]:
            G = d.pivot(index="image", columns="model", values=v).loc[D.index]
            ok = G.notna().all(axis=1).to_numpy()
            f = G.to_numpy()[ok].argmin(1)
            flags[v] = f
            line.append(f"{v} {worst[ok][np.arange(ok.sum()), f].mean():.0%}")
            result.append(dict(question="inside one image", material=k, version=v, images=ok.sum(), value=worst[ok][np.arange(ok.sum()), f].mean()))
        changed = {v: int((flags[v] != flags["plain"]).sum()) for v in VERSIONS[1:]}
        print(f"   {k:8} ({len(D)} images) " + ", ".join(line) + f" | flags changed against plain: {changed}; fit: {(flags['fit'] != flags['fit_consensus']).sum()}")

    print("\n2. ACROSS IMAGES: AUC for telling bad masks from good ones (0.5 = luck), [95% interval], and gain over plain")
    for k, cut in BAD.items():
        d = t[t.material == k].dropna(subset=VERSIONS)
        bad = (d.dice < cut).to_numpy()
        where = {q: np.flatnonzero(d.sequence == q) for q in seqs}
        pick = [np.concatenate([where[q] for q in dr]) for dr in draws]
        boots = {}
        print(f"   {k}: bad = Dice below {cut}: {bad.sum()} of {len(d)} masks, {d[bad].image.nunique()} images, {d[bad].sequence.nunique()} sequences")
        for v in VERSIONS + ["fit", "fit_consensus"]:
            x = d[v].to_numpy()
            boots[v] = np.array([auc(x[p], bad[p]) for p in pick])
            base = "fit" if v.startswith("fit") else "plain"
            lo, hi = np.nanpercentile(boots[v], [2.5, 97.5])
            glo, ghi = np.nanpercentile(boots[v] - boots[base], [2.5, 97.5])
            gain = auc(x, bad) - auc(d[base].to_numpy(), bad)
            rho = spearmanr(x, d.dice).statistic
            print(f"      {v:14} {auc(x, bad):.2f} [{lo:.2f} to {hi:.2f}]  gain {gain:+.2f} [{glo:+.2f} to {ghi:+.2f}]  rank correlation with Dice {rho:+.2f}")
            result.append(dict(question="across images", material=k, version=v, images=d.image.nunique(), value=auc(x, bad), low=lo, high=hi,
                               gain_over_plain=gain, gain_low=glo, gain_high=ghi, rho_with_dice=rho))
    pd.DataFrame(result).to_csv(HERE / "match_brightness_summary.csv", index=False, float_format="%.4f")
