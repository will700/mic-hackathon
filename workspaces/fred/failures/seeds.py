"""Does "lamella in one piece first, then image fit" hold up when image fit's random sampling changes? 132 dev images.

Run:  python seeds.py 5     time it on 5 images
      python seeds.py       all 132 images, 20 seeds; saves seeds_scores.npz and seeds.csv

Image fit (energy_l1) learns what each material looks like from 4,000 random pixels per material. A new seed draws new pixels.
This uses the judge's own version (workspaces/will/overnight/judge/overnight_judge.py, _energy_l1, half resolution) and checks that seed 0 gives the
judge's exact scores. One extra run, "every pixel", uses no sampling at all.
One-piece rule: drop masks with more than 0.1% of the lamella outside its biggest piece (full resolution); keep all if all four break it.
The 0.1% was chosen earlier on these same images, so the gain is still a little flattering.
"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "standalone"), str(HERE.parents[1] / "will/overnight/judge")]
import overnight_judge as J
from per_class import DEV, SEQ, key, read, rows

SEEDS = list(range(20))


def slots(i):
    return np.array(list("ABCD"))[np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)]      # Will's shuffle


def one_image(i):
    raw = read(rows[i]["image"])
    img = J._prep_image(raw, 2)
    ms = [J._prep_mask(read(rows[i][f"label_{s}"]), 2, False) for s in slots(i)]
    m3 = ndi.gaussian_filter(img, 3)
    sd = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 3) - m3 * m3, 0))
    F = np.stack([m3, ndi.gaussian_filter(img, 8), np.log(sd + 1e-3)], -1).reshape(-1, 3)
    F = (F - F.mean(0)) / (F.std(0) + 1e-6)
    L = np.stack([m.ravel() for m in ms], 1).astype(int)
    agree = (L == L[:, :1]).all(1)
    border = np.array([((m != np.roll(m, 1, 0)) | (m != np.roll(m, 1, 1))).sum() for m in ms], float)
    where = [np.flatnonzero(agree & (L[:, 0] == k)) for k in range(5)]
    fit = []
    for seed in SEEDS + [None]:
        rng, ll = np.random.default_rng(seed), np.full((len(F), 5), -1e9)
        for k, p in enumerate(where):
            if len(p) < 20:
                continue
            Z = F[p if seed is None else rng.choice(p, min(4000, len(p)), replace=False)]
            C = np.cov(Z.T) + 1e-3 * np.eye(3)
            d = F - Z.mean(0)
            ll[:, k] = -0.5 * (np.einsum("ij,ij->i", d @ np.linalg.inv(C), d) + np.linalg.slogdet(C)[1])
        lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
        fit.append([lp[np.arange(len(L)), L[:, a]].sum() for a in range(4)])
    fit = np.array(fit)
    assert np.allclose(fit[0] - border, J._energy_l1(img, ms), rtol=1e-5), i
    return fit, border, 16 if raw.dtype == np.uint16 else 8


if __name__ == "__main__":
    ids = DEV[:: len(DEV) // int(sys.argv[1])][: int(sys.argv[1])] if len(sys.argv) > 1 else DEV
    start = time.time()
    with ProcessPoolExecutor(3) as pool:
        done = list(pool.map(one_image, ids))
    took = time.time() - start
    print(f"{len(ids)} images in {took:.0f} s; all 132 would take about {took / len(ids) * 132 / 60:.1f} minutes")
    if len(sys.argv) > 1:
        sys.exit()
    fit, border, bits = (np.array([d[k] for d in done]) for k in range(3))      # image x seed x mask, image x mask, image
    score = fit - border[:, None]
    made = np.array([[key[i][s] for s in slots(i)] for i in DEV])
    shape = pd.read_csv(HERE.parent / "standalone/shape_rules_measured.csv").sort_values(["image", "mask"])
    assert (shape.made_by.to_numpy().reshape(-1, 4) == made).all()
    bad = shape["one piece"].to_numpy().reshape(-1, 4) > 0.001
    bad[bad.all(1)] = False
    np.savez_compressed(HERE / "seeds_scores.npz", fit=fit, border=border, bits=bits, made=made, bad=bad, ids=np.array(DEV))
    truth = made == "proofread"
    hit = lambda s: np.take_along_axis(truth[:, None], s.argmax(-1)[..., None], -1)[..., 0].astype(float)      # image x seed
    plain, rule = hit(score), hit(np.where(bad[:, None], -np.inf, score))
    seq = np.array([SEQ[i] for i in DEV])
    seqs = np.unique(seq)
    W = np.array([(seq == s) / (seq == s).sum() for s in seqs])
    out = pd.DataFrame(dict(seed=SEEDS + ["every pixel"], plain=plain.mean(0), rule=rule.mean(0), plain_seq=(W @ plain).mean(0), rule_seq=(W @ rule).mean(0),
                            fixed=((rule > plain).sum(0)), broke=((rule < plain).sum(0))))
    out["gain"], out["gain_seq"] = out.rule - out.plain, out.rule_seq - out.plain_seq
    out.to_csv(HERE / "seeds.csv", index=False, float_format="%.4f")
    print(out.to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    s = out.iloc[:20]
    print("\nover 20 seeds: mean, spread (sd), min, max")
    print(s.drop(columns="seed").agg(["mean", "std", "min", "max"]).T.round(3).to_string())
    d = (rule - plain)[:, :20].mean(1)                      # gain of each image, averaged over seeds
    rng = np.random.default_rng(0)
    draws = rng.multinomial(len(seqs), np.ones(len(seqs)) / len(seqs), size=10000)
    n = np.array([(seq == q).sum() for q in seqs])
    for name, v in (("plain", plain[:, :20].mean(1)), ("with rule", rule[:, :20].mean(1)), ("gain", d)):
        per = W @ v
        a, b = draws @ (per * n) / (draws @ n), draws @ per / len(seqs)
        print(f"{name:10s} per image {v.mean():.1%} [{np.percentile(a, 2.5):.1%} to {np.percentile(a, 97.5):.1%}]   per sequence {per.mean():.1%} [{np.percentile(b, 2.5):.1%} to {np.percentile(b, 97.5):.1%}]")
    per = pd.Series(W @ d, seqs)
    print("sequences better:", per[per > 1e-9].round(2).to_dict(), "worse:", per[per < -1e-9].round(2).to_dict())
    tot = pd.Series(d).groupby(seq).sum()
    print(f"images gained in all {d.sum():.1f}; by sequence {tot[tot.abs() > 1e-9].round(1).to_dict()}; gain without the biggest sequence: {(d.sum() - tot.max()) / (len(d) - n[list(seqs).index(tot.idxmax())]):.1%}")
    flip = (score[:, :20].argmax(-1) != score[:, :1].argmax(-1)).any(1)
    print(f"images whose pick depends on the seed: {flip.sum()}")
    for b in (8, 16):
        m = bits == b
        print(f"{b}-bit: {m.sum()} images, {len(set(seq[m]))} sequences; plain {plain[m, :20].mean():.1%}, with rule {rule[m, :20].mean():.1%}")
