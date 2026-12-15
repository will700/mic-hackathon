"""Mark each material separately: which ones do the models get wrong, and can a one-mask grade tell?

Run:  python per_class.py        (several minutes; reads data/fibsem/data.zip, the 132 dev images only)

Part 1  Dice against the proofread mask, per material and per model, at full resolution.
        Dice = overlap score: 1 = identical, 0 = no overlap. If only one of the two masks has the material, it is 0.
        If neither has it, there is nothing to score ("undefined") and the image is skipped for that material.
Part 2  Grade each model mask on its own, one material at a time (half resolution, no levelling), then ask whether
        the grade puts the 3 model masks in the right order. The proofread mask is the answer, so it is not graded.
          self_fit   how well the pixels given this label match what the mask itself says this material looks like
          edges      how strong the picture's edges are along this material's borders
          physics    Pt: share of it on the wrong side of the lamella. Lamella: number of pieces. Cracks: share of
                     crack area in pieces that do not touch the lamella. Vacuum: area trapped inside the lamella
"""
import csv
import io
import json
import subprocess
import sys
import time
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import tifffile
from scipy import ndimage as ndi
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "workspaces/will/sweep-lamella"))
import signals as S                                     # Will's code: _gauss_fit and _gauss_lp

git = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=ROOT,
                     capture_output=True, text=True, check=True).stdout.strip()
DATA = Path(git).parent / "data/fibsem"
ZIP = zipfile.ZipFile(DATA / "data.zip")
split = json.load(open(ROOT / "shared/splits/lamella_split.json"))
DEV = sorted(split["dev"])                              # the 37 holdout images are never opened
SEQ = {i: c["cluster_id"] for c in split["clusters"] for i in c["ids"]}
rows = {r["image_id"]: r for r in csv.DictReader(open(DATA / "data.csv"))}
key = {r["image_id"]: r for r in csv.DictReader(open(DATA / "key.csv")) if r["image_id"] in SEQ and r["image_id"] in DEV}
NAMES = {0: "background", 1: "Pt", 2: "lamella", 3: "cracks", 4: "vacuum"}
MODELS = ["model_1", "model_2", "model_3"]
GRADES = ["self_fit", "edges", "physics"]


def read(path):
    a = tifffile.imread(io.BytesIO(ZIP.read(path)))
    return a[..., 0] if a.ndim == 3 else a


def features(img):
    m = ndi.gaussian_filter(img, 3)
    sd = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 3) - m * m, 0))
    F = np.stack([m, ndi.gaussian_filter(img, 8), np.log(sd + 1e-3)], -1).reshape(-1, 3)
    return (F - F.mean(0)) / (F.std(0) + 1e-6)


def physics(mask, k):
    """Higher = better, so every count of something wrong is made negative. None if the rule cannot be applied."""
    lam = mask == 2
    if k == 1:
        pt = mask == 1
        below, above = (lam[:-1] & pt[1:]).sum(), (lam[1:] & pt[:-1]).sum()
        right, left = (lam[:, :-1] & pt[:, 1:]).sum(), (lam[:, 1:] & pt[:, :-1]).sum()
        total = below + above + left + right
        return -(min(below, above) + min(left, right)) / total if total else None
    if k == 2:
        return -ndi.label(lam)[1]
    blobs, n = ndi.label(mask == k)
    if n == 0:
        return None
    if k == 3:
        near = np.unique(blobs[ndi.binary_dilation(lam)])
        return -1 + np.isin(blobs[blobs > 0], near).mean()
    trapped = 0
    for b, box in enumerate(ndi.find_objects(blobs), 1):
        box = tuple(slice(max(0, s.start - 1), s.stop + 1) for s in box)
        blob = blobs[box] == b
        ring = ndi.binary_dilation(blob) & ~blob
        if ring.any() and (mask[box][ring] == 2).mean() >= 0.9:
            trapped += int(blob.sum())
    return -trapped


def one_image(i):
    slot = {key[i][s]: s for s in "ABCD"}
    full = {who: read(rows[i][f"label_{s}"]).astype(np.uint8) for who, s in slot.items()}
    truth = full["proofread"]
    a = read(rows[i]["image"]).astype(np.float32)
    lo, hi = np.percentile(a, [1, 99])
    img = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1).reshape(512, 2, 768, 2).mean((1, 3))
    F, g = features(img), ndi.gaussian_gradient_magnitude(img, 1.5)
    out, swaps = [], {m: np.zeros((5, 5), int) for m in MODELS}
    for m in MODELS:
        big = full[m]
        swaps[m] = np.bincount(truth.ravel().astype(int) * 5 + big.ravel(), minlength=25).reshape(5, 5)
        mask = big[::2, ::2]
        L = mask.reshape(-1, 1)
        model = S._gauss_fit(F, L, np.ones(len(L), bool), per=10 ** 9)      # all pixels, no random choice
        lp = np.maximum(S._gauss_lp(model, F)[np.arange(len(L)), L[:, 0]], -20)
        for k in NAMES:
            t, p, both = (truth == k).sum(), (big == k).sum(), swaps[m][k, k]
            own = L[:, 0] == k
            border = np.zeros_like(mask, bool)
            border[:, 1:] |= (mask[:, 1:] != mask[:, :-1]) & ((mask[:, 1:] == k) | (mask[:, :-1] == k))
            border[1:] |= (mask[1:] != mask[:-1]) & ((mask[1:] == k) | (mask[:-1] == k))
            out.append(dict(image=i, sequence=SEQ[i], model=m, material=NAMES[k], truth_px=t, model_px=p,
                            dice=2 * both / (t + p) if t + p else np.nan,
                            self_fit=lp[own].mean() if k in model else np.nan,
                            edges=g[border].mean() / np.median(g) if border.any() else np.nan,
                            physics=physics(mask, k) if k and own.any() else np.nan))
    return out, swaps


def interval(values, sequences, rng, n=4000):
    """95% interval for a mean, re-drawing whole milling sequences, as images in a sequence are near-copies."""
    g = pd.DataFrame(dict(v=values, s=sequences)).dropna().groupby("s")["v"].agg(["sum", "count"]).to_numpy()
    pick = rng.integers(0, len(g), (n, len(g)))
    return np.percentile(g[pick, 0].sum(1) / g[pick, 1].sum(1), [2.5, 97.5])


def shared_worst(v):
    low = np.isclose(v, np.min(v))
    return low / low.sum()


if __name__ == "__main__":
    start = time.time()
    with ProcessPoolExecutor(3) as pool:
        done = list(pool.map(one_image, DEV))
    t = pd.DataFrame([r for out, _ in done for r in out])
    t["physics"] = t["physics"].astype(float)
    t.to_csv(HERE / "per_class.csv", index=False, float_format="%.6g")
    print(f"{len(DEV)} dev images in {time.time() - start:.0f} s")
    rng = np.random.default_rng(0)

    # ---------- Part 1 ----------
    part1 = []
    for k in NAMES.values():
        d = t[t["material"] == k]
        D = d.pivot(index="image", columns="model", values="dice")[MODELS]
        ok = D.dropna()                                 # every model can be scored on these images
        seqs = [SEQ[i] for i in ok.index]
        worst = np.array([shared_worst(v) for v in ok.to_numpy()])
        tp = d.pivot(index="image", columns="model", values="truth_px")[MODELS]
        mp = d.pivot(index="image", columns="model", values="model_px")[MODELS]
        for n, m in enumerate(MODELS):
            gap = ok[m] - ok.drop(columns=m).mean(axis=1)
            lo, hi = interval(gap.to_numpy(), seqs, rng)
            wlo, whi = interval(worst[:, n], seqs, rng)
            part1.append(dict(material=k, model=m, undefined=int(D[m].isna().sum()), missed=int(((tp[m] > 0) & (mp[m] == 0)).sum()),
                              invented=int(((tp[m] == 0) & (mp[m] > 0)).sum()), images=len(ok), mean=D[m].mean(), median=D[m].median(),
                              mean_when_in_truth=D[m][tp[m] > 0].mean(), below_0_8=(D[m] < 0.8).mean(),
                              worst_share=worst[:, n].mean(), worst_lo=wlo, worst_hi=whi, gap_to_others=gap.mean(), gap_lo=lo, gap_hi=hi))
    part1 = pd.DataFrame(part1)
    part1.to_csv(HERE / "per_class_models.csv", index=False, float_format="%.4f")
    print("\nPART 1. images = images where all three models can be scored")
    print(part1.to_string(index=False, float_format=lambda v: f"{v:.3f}"))

    swaps = sum(s[m] for _, s in done for m in MODELS)
    wrong = swaps - np.diag(np.diag(swaps))
    pairs = sorted(((wrong[a, b] / wrong.sum(), NAMES[a], NAMES[b]) for a in NAMES for b in NAMES if a != b), reverse=True)
    print("\nWhere the wrong pixels are, all models together (truth -> model said):")
    for share, a, b in pairs[:8]:
        print(f"   {share:5.1%}  {a} -> {b}")

    # ---------- Part 2 ----------
    part2 = []
    for k in NAMES.values():
        d = t[t["material"] == k]
        for grade in GRADES:
            rho, hit, luck, rs, hs, spread = [], [], [], [], [], []
            for i, g in d.groupby("image"):
                g = g.dropna(subset=["dice", grade])    # a mask without the material cannot be graded on it
                if len(g) < 2 or g["dice"].max() - g["dice"].min() < 1e-9:
                    continue
                w, f = shared_worst(g["dice"].to_numpy()) > 0, shared_worst(g[grade].to_numpy())
                hit.append((w * f).sum())
                luck.append(w.mean())
                hs.append(SEQ[i])
                if len(g) == 3:                         # a tied grade gives no order, so it counts as 0
                    rho.append(spearmanr(g[grade], g["dice"]).statistic if g[grade].nunique() > 1 else 0.0)
                    rs.append(SEQ[i])
            if not hit:
                continue
            row = dict(material=k, grade=grade, images=len(hit), finds_worst=np.mean(hit), luck=np.mean(luck))
            row["above_luck_lo"], row["above_luck_hi"] = interval(np.subtract(hit, luck), hs, rng)
            row["images_rho"], row["rho"] = len(rho), np.mean(rho)
            row["rho_lo"], row["rho_hi"] = interval(rho, rs, rng)
            both = d.dropna(subset=["dice", grade])
            row["pooled_rho"] = spearmanr(both[grade], both["dice"]).statistic
            part2.append(row)
    part2 = pd.DataFrame(part2)
    part2.to_csv(HERE / "per_class_grades.csv", index=False, float_format="%.4f")
    print("\nPART 2. rho: 1 = always the right order, 0 = no better than luck")
    print(part2.to_string(index=False, float_format=lambda v: f"{v:.3f}"))
