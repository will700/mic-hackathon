# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "tifffile", "imagecodecs", "scipy"]
# ///
"""Spectral texture check on the lamella set: does a candidate's labelling agree with the local Fourier texture?

Per image: log-Gabor filter bank applied in Fourier space (FFT of image x kernel), local energy per scale and
orientation, plus local mean and contrast -> a feature vector per pixel (half resolution).
Per class: a Gaussian model of those features, learned from pixels where all 4 candidates agree, pooled over the
OTHER half of the images (2-fold by image), so no answer key and no self-fitting is used.
Per candidate: mean log-posterior of its own label over the pixels where the candidates disagree. Highest = our guess
for the proofread label. The key is read only at the end, to score the guess.

Run: uv run lamella_fft.py   (caches features in data/_work/fft_lamella/)"""
import csv, json, sys
from pathlib import Path
import numpy as np, tifffile
from scipy import ndimage as ndi

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
LAM = ROOT / "data" / "fibsem"
CACHE = ROOT / "data" / "_work" / "fft_lamella"; CACHE.mkdir(parents=True, exist_ok=True)
SLOTS = "ABCD"
rows = list(csv.DictReader(open(LAM / "data.csv")))

H, W = 512, 768
fy = np.fft.fftfreq(H)[:, None]; fx = np.fft.fftfreq(W)[None, :]
rad = np.hypot(fx, fy); rad[0, 0] = 1; ang = np.arctan2(fy, fx)
WAVELENGTHS = [3, 6, 12, 24]            # pixels at half resolution
ORIENTS = np.arange(4) * np.pi / 4
def loggabor(wl, th):
    f0 = 1 / wl
    radial = np.exp(-(np.log(rad / f0)) ** 2 / (2 * np.log(0.55) ** 2)); radial[0, 0] = 0
    d = np.angle(np.exp(1j * (ang - th)))  # one-sided (analytic) so the response is complex
    return radial * np.exp(-d ** 2 / (2 * (np.pi / 8) ** 2))
BANK = [loggabor(wl, th) for wl in WAVELENGTHS for th in ORIENTS]

def features(img):
    a = img.astype(np.float32)
    lo, hi = np.percentile(a, [1, 99]); a = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
    a = a.reshape(H, 2, W, 2).mean((1, 3))
    F = np.fft.fft2(a - a.mean())
    feats = [np.log(ndi.gaussian_filter(np.abs(np.fft.ifft2(F * g)), 2) + 1e-4) for g in BANK]
    m = ndi.gaussian_filter(a, 3); sd = np.sqrt(np.maximum(ndi.gaussian_filter(a * a, 3) - m * m, 0))
    feats += [m, ndi.gaussian_filter(a, 8), np.log(sd + 1e-3)]
    X = np.stack(feats, -1).reshape(-1, len(feats))
    return ((X - X.mean(0)) / (X.std(0) + 1e-6)).astype(np.float32)  # per-image z-score: 8 vs 16 bit, gain

def load(i):
    c = CACHE / f"{i:03d}.npz"
    if c.exists():
        z = np.load(c); return z["X"], z["L"]
    r = rows[i]
    img = tifffile.imread(LAM / r["image"]); img = img[..., 0] if img.ndim == 3 else img
    L = np.stack([tifffile.imread(LAM / r[f"label_{s}"])[::2, ::2] for s in SLOTS], -1).reshape(-1, 4).astype(np.uint8)
    X = features(img); np.savez(c, X=X, L=L); return X, L

N = len(rows)
data = []
for i in range(N):
    data.append(load(i))
    if i % 20 == 0: print("features", i, file=sys.stderr)
# FEATS=gabor (16 filter-bank columns), intensity (local mean x2 + contrast), or all (default)
import os
COLS = {"gabor": slice(0, 16), "intensity": slice(16, 19), "all": slice(0, 19)}[os.environ.get("FEATS", "all")]
data = [(X[:, COLS], L) for X, L in data]
K, Dm = 5, data[0][0].shape[1]
rng = np.random.default_rng(0)

def fit(idx, per=1500):
    """Full-covariance Gaussian per class, on pixels where all 4 candidates agree."""
    by = {k: [] for k in range(K)}
    for i in idx:
        X, L = data[i]; agree = (L == L[:, :1]).all(1)
        for k in range(K):
            p = np.flatnonzero(agree & (L[:, 0] == k))
            if len(p): by[k].append(X[rng.choice(p, min(per, len(p)), replace=False)])
    models = {}
    for k, v in by.items():
        if not v: continue
        Z = np.concatenate(v); mu = Z.mean(0); C = np.cov(Z.T) + 1e-3 * np.eye(Dm)
        Ci = np.linalg.inv(C); _, ld = np.linalg.slogdet(C)
        models[k] = (mu, Ci, ld, np.log(len(Z)))
    return models

def logpost(models, X):
    ks = sorted(models); ll = np.empty((len(X), K)); ll[:] = -1e9
    for k in ks:
        mu, Ci, ld, _ = models[k]; d = X - mu
        ll[:, k] = -0.5 * (np.einsum("ij,jk,ik->i", d, Ci, d) + ld)
    return ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)

key = {r["image_id"]: r for r in csv.DictReader(open(LAM / "key.csv"))}
fold = np.arange(N) % 2
results = []
for f in (0, 1):
    models = fit(np.flatnonzero(fold != f))
    for i in np.flatnonzero(fold == f):
        X, L = data[i]; dis = ~(L == L[:, :1]).all(1)
        lp = logpost(models, X[dis]); Ld = L[dis]
        scores = [float(lp[np.arange(len(Ld)), Ld[:, s]].mean()) for s in range(4)]
        # within-image variant: class models from this image's own agreement pixels only
        own = fit([i], per=4000); lpo = logpost(own, X[dis])
        own_scores = [float(lpo[np.arange(len(Ld)), Ld[:, s]].mean()) for s in range(4)]
        img_id = rows[i]["image_id"]; roles = [key[img_id][s] for s in SLOTS]
        bits = 16 if tifffile.TiffFile(LAM / rows[i]["image"]).pages[0].bitspersample == 16 else 8
        results.append(dict(id=img_id, roles=roles, scores=scores, own=own_scores, n_dis=int(dis.sum()), bits=bits))

def report(name, key_):
    hit = np.mean([r["roles"][int(np.argmax(r[key_]))] == "proofread" for r in results])
    rank = np.mean([1 + sorted(r[key_], reverse=True).index(r[key_][r["roles"].index("proofread")]) for r in results])
    by = {b: np.mean([r["roles"][int(np.argmax(r[key_]))] == "proofread" for r in results if r["bits"] == b]) for b in (8, 16)}
    # mean rank of each role
    roles = {}
    for r in results:
        order = np.argsort(r[key_])[::-1]
        for pos, s in enumerate(order): roles.setdefault(r["roles"][s], []).append(pos + 1)
    print(f"{name}: proofread top-1 {hit:.1%}  mean rank {rank:.2f}  8-bit {by[8]:.1%} 16-bit {by[16]:.1%}  "
          + "  ".join(f"{k} {np.mean(v):.2f}" for k, v in sorted(roles.items())))
print(f"images {len(results)}, disagreement pixels per image (half res) median {int(np.median([r['n_dis'] for r in results]))}")
report("pooled across images (2-fold)", "scores")
report("within each image only      ", "own")
json.dump(results, open(CACHE / f"results_{os.environ.get('FEATS', 'all')}.json", "w"))
