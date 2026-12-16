"""Fred's idea (16 Dec): the proofread mask's borders should follow the lines in the image. Look half only; the check half is not read.

For each mask, E = how sharply its labels change (its borders), L = how sharply brightness changes, both blurred by s pixels (chunkier edges = bigger s).
List fixed before any score was seen. Higher = better, each in a version over all borders and one near places where the four masks disagree:
  cross s      mean brightness change ACROSS the border (strength and direction together)
  along s      direction only: 1 if the border runs exactly along the image lines, whatever their strength
  aligned s    cross s divided by the total border and image gradient energy (normalised cross correlation of the gradients)
  angles s     plain Fourier: do E and L have the same mix of line directions? Position is lost. (all borders only)
  overlap b    Fourier with position kept (cross-spectrum) for wavelengths b pixels (all borders only)
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import viewer as v

SIZES, BANDS = (1, 2, 4, 8), ((4, 16), (16, 64), (64, 256))
LOOK = [i for n, i in enumerate(v.DEV) if v.IS_LOOK[n]]


def crop(m):
    """Around lamella and Pt in any of the four masks, so the trench walls do not dominate."""
    u = np.any([(m[k] == 1) | (m[k] == 2) for k in v.MAKERS], axis=0)
    u = ndi.binary_opening(u, np.ones((9, 9)))
    ys, xs = np.nonzero(u)
    return slice(max(ys.min() - 40, 0), ys.max() + 41), slice(max(xs.min() - 40, 0), xs.max() + 41)


def grad(a, s):
    return np.stack([ndi.gaussian_filter(a, s, order=o) for o in ((1, 0), (0, 1))])


def angle_mix(F, fy, fx):
    r, t = np.hypot(fy, fx), np.arctan2(fy, fx) % np.pi
    use = (r > 1 / 256) & (r < 1 / 4)
    h = np.bincount((t[use] / np.pi * 36).astype(int) % 36, np.abs(F[use]) ** 2 * r[use], 36)
    return h / h.sum()


def measure(i):
    img, m = v.load(i)
    c = crop(m)
    a, masks = img[c].astype(np.float32) / 255, {k: m[k][c] for k in v.MAKERS}
    differ = np.any([masks[k] != masks["proofread"] for k in v.MODELS], axis=0)      # symmetric: where not all four agree
    win = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))
    fy, fx = np.meshgrid(np.fft.fftfreq(a.shape[0]), np.fft.fftfreq(a.shape[1]), indexing="ij")
    ft = lambda x: np.fft.fft2((x - x.mean()) * win)
    out = {k: {} for k in v.MAKERS}
    for s in SIZES:
        gi = grad(a, s)
        L = np.hypot(*gi)
        near = ndi.binary_dilation(differ, iterations=2 * s)
        FL = ft(L)
        for k, l in masks.items():
            up = both = sq = 0
            E = np.zeros_like(a)
            for q in np.unique(l):
                g = grad((l == q).astype(np.float32), s)
                n, d = np.hypot(*g), np.abs((g * gi).sum(0))
                E, up, both, sq = E + n, up + d, both + n * L, sq + n ** 2
            for name, w in (("all", 1.0), ("disputed", near)):
                out[k][f"cross {s}, {name}"] = float((up * w).sum() / ((E * w).sum() + 1e-9))
                out[k][f"aligned {s}, {name}"] = float((up * w).sum() / (np.sqrt((sq * w).sum() * (L ** 2 * w).sum()) + 1e-9))
                out[k][f"along {s}, {name}"] = float((up * w).sum() / ((both * w).sum() + 1e-9))
            FE = ft(E)
            out[k][f"angles {s}, all"] = float(np.corrcoef(angle_mix(FE, fy, fx), angle_mix(FL, fy, fx))[0, 1])
            if s == 1:
                r = np.hypot(fy, fx)
                for lo, hi in BANDS:
                    b = (r > 1 / hi) & (r <= 1 / lo)
                    out[k][f"overlap {lo} to {hi}, all"] = float((FE[b] * FL[b].conj()).real.sum() / np.sqrt((abs(FE[b]) ** 2).sum() * (abs(FL[b]) ** 2).sum()))
    return [dict(image=i, mask=k, **x) for k, x in out.items()]


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as p:
        t = pd.DataFrame([r for x in p.map(measure, LOOK) for r in x])
    t.to_csv("lines_scores_look.csv", index=False)
    print(len(t), "rows")
