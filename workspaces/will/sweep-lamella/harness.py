"""Lamella sweep harness. DEV IMAGES ONLY (117 of 169, shared/splits/lamella_split.json); the 52 holdout images are
never loaded. Candidate order is shuffled per image and slot letters are dropped, so a signal sees only
(image, 4 label maps in random order). The key is read only inside `evaluate`.

Everything is at half resolution (768 x 512). Per image the cache holds:
  img  float32 (512, 768), 1-99 percentile normalised to 0..1
  L    uint8   (512*768, 4) labels of the 4 shuffled candidates, flattened
  X    float32 (512*768, 19) per-pixel features from ../fft-texture/lamella_fft.py (16 log-Gabor energies,
       local mean sigma 3 and 8, log local contrast), z-scored within the image; computed without labels
"""
import csv, json
from pathlib import Path
import numpy as np, tifffile
from scipy.stats import spearmanr

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
LAM = ROOT / "data" / "fibsem"
FFT = ROOT / "data" / "_work" / "fft_lamella"
CACHE = ROOT / "data" / "_work" / "sweep_lamella"; CACHE.mkdir(parents=True, exist_ok=True)
SPLIT = json.load(open(ROOT / "shared" / "splits" / "lamella_split.json"))
DEV = sorted(SPLIT["dev"])
FOLD = {i: int(f.split("_")[1]) for f, ids in SPLIT["dev_folds"].items() for i in ids}
H, W, K = 512, 768, 5
_rows = {r["image_id"]: (n, r) for n, r in enumerate(csv.DictReader(open(LAM / "data.csv")))}


def _perm(image_id):
    return np.random.default_rng(int(image_id[4:]) * 7919 + 13).permutation(4)  # fixed per image, no slot letters


def load(image_id):
    """Dict with img, L (shuffled), X, id, fold. No key."""
    assert image_id in FOLD, "dev images only"
    c = CACHE / f"{image_id}.npz"
    if not c.exists():
        n, r = _rows[image_id]
        z = np.load(FFT / f"{n:03d}.npz")
        a = tifffile.imread(LAM / r["image"]); a = (a[..., 0] if a.ndim == 3 else a).astype(np.float32)
        lo, hi = np.percentile(a, [1, 99]); a = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1).reshape(H, 2, W, 2).mean((1, 3))
        bits = tifffile.TiffFile(LAM / r["image"]).pages[0].bitspersample
        np.savez(c, img=a.astype(np.float32), L=z["L"][:, _perm(image_id)], X=z["X"], bits=bits)
    z = np.load(c)
    return dict(id=image_id, fold=FOLD[image_id], img=z["img"], L=z["L"], X=z["X"], bits=int(z["bits"]))


def _truth():
    key = {r["image_id"]: r for r in csv.DictReader(open(LAM / "key.csv"))}
    out = {}
    for i in DEV:
        roles = np.array([key[i][s] for s in "ABCD"])[_perm(i)]
        L = load(i)["L"]; p = int(np.flatnonzero(roles == "proofread")[0])
        acc = (L == L[:, p:p + 1]).mean(0)  # pixel accuracy against the proofread label
        out[i] = dict(roles=roles, p=p, acc=acc, bits=load(i)["bits"])
    return out


_T = None
def evaluate(scores):
    """scores: {image_id: 4 floats, higher = better}. Returns metrics on dev, per fold too. Ties broken randomly."""
    global _T
    _T = _T or _truth()
    rng = np.random.default_rng(0)
    top1, rank, rho, per_fold, by_bits = [], [], [], {f: [] for f in range(5)}, {8: [], 16: []}
    for i, s in scores.items():
        s = np.asarray(s, float) + rng.uniform(0, 1e-9, 4)
        t = _T[i]; order = np.argsort(-s)
        hit = order[0] == t["p"]; top1.append(hit); per_fold[FOLD[i]].append(hit); by_bits[t["bits"]].append(hit)
        rank.append(1 + int(np.flatnonzero(order == t["p"])[0]))
        rho.append(spearmanr(s, t["acc"]).statistic)
    return dict(top1=float(np.mean(top1)), mean_rank=float(np.mean(rank)), rho=float(np.nanmean(rho)),
                folds=[float(np.mean(v)) for v in per_fold.values()], top1_8bit=float(np.mean(by_bits[8])),
                top1_16bit=float(np.mean(by_bits[16])), n=len(scores))
