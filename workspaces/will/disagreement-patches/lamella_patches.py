# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy"]
# ///
"""Disagreement patches on the lamella set: find where the 4 candidates disagree, judge each patch against the image.

Per image (half resolution, features cached by ../fft-texture/lamella_fft.py in data/_work/fft_lamella/):
  1. Disputed pixels = where the 4 candidates do not all agree. Patches = their 8-connected pieces.
  2. Inside each patch, group candidates whose labels there are identical. "Odd one out" = a 3-vs-1 patch.
  3. Judge = the within-image brightness/contrast check of the texture note: a Gaussian per class fitted on this
     image's agreement pixels (never the key); each candidate's patch score = mean log-posterior of its labels.
The key is read only to score: the proofread label is the truth inside every patch. Dev images only (117 of 169,
`shared/splits/lamella_split.json`); slot order shuffled per image.

Run: SPLIT=pattern|blob uv run lamella_patches.py   (needs the fft_lamella cache; about 1 min)"""
import csv, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
LAM = ROOT / "data" / "fibsem"
CACHE = ROOT / "data" / "_work" / "fft_lamella"
OUT = ROOT / "data" / "_work" / "lamella_patches"; OUT.mkdir(parents=True, exist_ok=True)
H, W, K = 512, 768, 5
INTENSITY = slice(16, 19)   # local mean (sigma 3, 8) and log local contrast: the best judge in the texture note
import os
SPLIT = os.environ.get("SPLIT", "pattern")  # pattern | blob
MIN_PATCH = 4               # pixels at half resolution; smaller pieces are kept in totals but marked tiny
rows = list(csv.DictReader(open(LAM / "data.csv")))
key = {r["image_id"]: r for r in csv.DictReader(open(LAM / "key.csv"))}
rng = np.random.default_rng(0)


def fit(X, L, per=4000):
    agree = (L == L[:, :1]).all(1); models = {}
    for k in range(K):
        p = np.flatnonzero(agree & (L[:, 0] == k))
        if len(p) < 20: continue
        Z = X[rng.choice(p, min(per, len(p)), replace=False)]
        C = np.cov(Z.T) + 1e-3 * np.eye(Z.shape[1])
        models[k] = (Z.mean(0), np.linalg.inv(C), np.linalg.slogdet(C)[1])
    return models


def logpost(models, X):
    ll = np.full((len(X), K), -1e9)
    for k, (mu, Ci, ld) in models.items():
        d = X - mu; ll[:, k] = -0.5 * (np.einsum("ij,jk,ik->i", d, Ci, d) + ld)
    return ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)


patches = []          # one dict per patch, all images
image_pick = []       # per image: which role wins most disputed pixels under the judge
DEV = set(json.load(open(ROOT / "shared" / "splits" / "lamella_split.json"))["dev"])   # the 52 holdout images are locked
for i, r in enumerate(rows):
    if r["image_id"] not in DEV: continue
    z = np.load(CACHE / f"{i:03d}.npz"); X, L = z["X"][:, INTENSITY], z["L"]
    perm = rng.permutation(4); L = L[:, perm]                   # team rule: shuffle slot order, never use slot letters
    roles = [key[r["image_id"]][s] for s in np.array(list("ABCD"))[perm]]; t = roles.index("proofread")
    dis = ~(L == L[:, :1]).all(1)
    if SPLIT == "pattern":   # one patch = connected pixels sharing the same 4 labels, so each patch has one pattern
        code = (L.astype(np.int32) * np.array([125, 25, 5, 1])).sum(1); lab = np.zeros(H * W, np.int64); n = 0
        for c in np.unique(code[dis]):
            l, m = ndi.label((dis & (code == c)).reshape(H, W), structure=np.ones((3, 3)))
            l = l.ravel(); lab[l > 0] = l[l > 0] + n; n += m
    else:                    # one patch = a connected piece of disputed pixels, whatever the labels in it
        lab, n = ndi.label(dis.reshape(H, W), structure=np.ones((3, 3))); lab = lab.ravel()
    lp = logpost(fit(X, L), X)
    won = np.zeros(4)
    order = np.argsort(lab, kind="stable"); bounds = np.searchsorted(lab[order], np.arange(1, n + 2))
    for p in range(n):
        px = order[bounds[p]:bounds[p + 1]]
        Lp = L[px]                                         # (npx, 4)
        score = lp[px[:, None], Lp].mean(0)                # judge score per candidate
        # groups of candidates with identical labels in the patch
        groups = {}
        for s in range(4): groups.setdefault(Lp[:, s].tobytes(), []).append(s)
        sizes = sorted((len(g) for g in groups.values()), reverse=True)
        big = [g for g in groups.values() if len(g) == sizes[0]]
        maj = big[rng.integers(len(big))]                  # largest group; ties broken at random
        # pixelwise majority vote, ties at random
        votes = np.stack([(Lp == k).sum(1) for k in range(K)], 1) + rng.random((len(px), K)) * 0.5
        vote = votes.argmax(1)
        win = int(np.argmax(score))
        truth = Lp[:, t]
        won[win] += len(px)
        patches.append(dict(
            img=i, n=len(px), kind="-".join(map(str, sizes)),
            lone_is_truth=bool(sizes == [3, 1] and [g for g in groups.values() if len(g) == 1][0] == [t]),
            err_vote=int((vote != truth).sum()), err_maj=int((Lp[:, maj[0]] != truth).sum()),
            err_judge=int((Lp[:, win] != truth).sum()),
            err_model={roles[s]: int((Lp[:, s] != truth).sum()) for s in range(4) if s != t},
            err_best=int(min((Lp[:, s] != truth).sum() for s in range(4) if s != t)),
            judge_is_truth=bool((Lp[:, win] == truth).all()), maj_is_truth=bool((Lp[:, maj[0]] == truth).all()),
            # how strongly the judge prefers something other than the majority group
            suspicion=float(score.max() - score[maj].max()),
        ))
    image_pick.append(roles[int(np.argmax(won))] == "proofread")

json.dump(patches, open(OUT / f"patches_{SPLIT}.json", "w"))
print(f"SPLIT={SPLIT}")
P = patches; npx = sum(p["n"] for p in P)
def pct(a, b): return f"{100 * a / b:.1f}%"
print(f"dev images {len(image_pick)}, patches {len(P)} ({sum(p['n'] >= MIN_PATCH for p in P)} of >= {MIN_PATCH} px), "
      f"disputed pixels {npx} ({pct(npx, len(image_pick) * H * W)} of all pixels)")
sz = np.array([p["n"] for p in P]); print(f"patch size px: median {np.median(sz):.0f}, 90th pct {np.percentile(sz, 90):.0f}, max {sz.max()}")

print("\n## Patch kinds (group sizes of identical candidates)")
kinds = {}
for p in P: kinds.setdefault(p["kind"], []).append(p)
for k, v in sorted(kinds.items(), key=lambda kv: -sum(p["n"] for p in kv[1])):
    m = sum(p["n"] for p in v)
    line = f"{k:8s} patches {len(v):6d}  pixels {pct(m, npx):>6s}  majority group = proofread {pct(sum(p['maj_is_truth'] for p in v), len(v))}" \
           f"  judge pick = proofread {pct(sum(p['judge_is_truth'] for p in v), len(v))}"
    if k == "3-1": line += f"  lone one is proofread {pct(sum(p['lone_is_truth'] for p in v), len(v))}"
    print(line)

print("\n## Error on disputed pixels vs the proofread label (lower is better)")
for name, f in [("model_1", lambda p: p["err_model"].get("model_1", 0)), ("model_2", lambda p: p["err_model"].get("model_2", 0)),
                ("model_3", lambda p: p["err_model"].get("model_3", 0)), ("pixel majority vote (4 incl. proofread)", lambda p: p["err_vote"]),
                ("patch majority group", lambda p: p["err_maj"]), ("judge's pick per patch", lambda p: p["err_judge"]),
                ("best model per patch (oracle)", lambda p: p["err_best"])]:
    print(f"{name:42s} {pct(sum(f(p) for p in P), npx)}")

print("\n## Review queue: start from the patch majority, review patches by judge suspicion")
tot = sum(p["err_maj"] for p in P)
for how, key_ in [("judge suspicion", lambda p: -p["suspicion"]), ("biggest patch first", lambda p: -p["n"]), ("random", None)]:
    Q = sorted(P, key=key_) if key_ else [P[j] for j in rng.permutation(len(P))]
    cum_n = np.cumsum([p["n"] for p in Q]) / npx; cum_e = np.cumsum([p["err_maj"] for p in Q]) / tot
    print(f"{how:22s} " + "  ".join(f"review {int(f*100)}% of disputed px -> {cum_e[np.searchsorted(cum_n, f)]:.0%} of errors"
                                     for f in (0.05, 0.1, 0.2, 0.5)))
print(f"(majority-group errors in total: {pct(tot, npx)} of disputed pixels)")
print(f"\nPer image, candidate winning most disputed pixels = proofread: {np.mean(image_pick):.1%} (chance 25%)")
