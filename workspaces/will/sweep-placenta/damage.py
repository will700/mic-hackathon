"""Synthetic damage at graded severity s in [0, 1], applied to a 256^3 boolean pseudo-truth.

Every function: f(pt, s, rng) -> new bool mask. s = 0 returns pt unchanged.
Scales are in 256^3 voxels (half of the original grid).
"""
import numpy as np
from scipy import ndimage as ndi

EDT = ndi.distance_transform_edt


def _cube_mask(shape, centres, half):
    out = np.zeros(shape, bool)
    for c in centres:
        sl = tuple(slice(max(0, x - half), min(n, x + half)) for x, n in zip(c, shape))
        out[sl] = True
    return out


def _ball_mask(shape, centres, r):
    out = np.zeros(shape, bool)
    g = np.mgrid[-r:r + 1, -r:r + 1, -r:r + 1]
    ball = (g ** 2).sum(0) <= r * r
    for c in centres:
        lo = [x - r for x in c]
        sl, bsl = [], []
        for x, n in zip(lo, shape):
            a, b = max(0, x), min(n, x + 2 * r + 1)
            sl.append(slice(a, b)); bsl.append(slice(a - x, b - x))
        out[tuple(sl)] |= ball[tuple(bsl)]
    return out


def _centres(where, n, rng):
    idx = np.flatnonzero(where)
    if len(idx) == 0 or n <= 0:
        return []
    pick = rng.choice(idx, size=min(n, len(idx)), replace=False)
    return np.stack(np.unravel_index(pick, where.shape), 1)


def _n_objects(pt, s, obj_vol, frac=0.3, fill=0.6):
    return int(round(s * frac * pt.sum() / (obj_vol * fill)))


def cut_cubes(pt, s, rng, half=8):
    n = _n_objects(pt, s, (2 * half) ** 3)
    return pt & ~_cube_mask(pt.shape, _centres(pt, n, rng), half)


def cut_balls(pt, s, rng, r=9):
    n = _n_objects(pt, s, 4.19 * r ** 3)
    return pt & ~_ball_mask(pt.shape, _centres(pt, n, rng), r)


def paste_cubes(pt, s, rng, half=8):
    # centred in background near tissue (within 12 voxels), like pasted blocks touching the tree
    near = ~pt & (EDT(~pt) <= 12)
    n = _n_objects(pt, s, (2 * half) ** 3, frac=0.25, fill=0.5)
    return pt | _cube_mask(pt.shape, _centres(near, n, rng), half)


def paste_balls(pt, s, rng, r=9):
    near = ~pt & (EDT(~pt) <= 12)
    n = _n_objects(pt, s, 4.19 * r ** 3, frac=0.25, fill=0.5)
    return pt | _ball_mask(pt.shape, _centres(near, n, rng), r)


def erode(pt, s, rng):
    return pt & (EDT(pt) > 0.5 + 2.5 * s) if s > 0 else pt


def dilate(pt, s, rng):
    return pt | (EDT(~pt) <= 0.5 + 2.5 * s) if s > 0 else pt


def speckle(pt, s, rng):
    p = 0.08 * s
    return pt ^ (rng.random(pt.shape, dtype=np.float32) < p)


def boundary_noise(pt, s, rng):
    if s == 0:
        return pt
    sdf = EDT(pt) - EDT(~pt)
    noise = ndi.gaussian_filter(rng.standard_normal(pt.shape, dtype=np.float32), 2.0)
    noise /= noise.std()
    return (sdf + 4.0 * s * noise) > 0


def remove_thin(pt, s, rng):
    """Morphological opening with a ball of radius r: removes branches thinner than ~2r."""
    if s == 0:
        return pt
    r = 1.0 + 4.0 * s
    core = EDT(pt) > r
    return pt & (EDT(~core) <= r)


def random_holes(pt, s, rng):
    r = 3
    n = _n_objects(pt, s, 4.19 * r ** 3, frac=0.25, fill=0.9)
    return pt & ~_ball_mask(pt.shape, _centres(pt, n, rng), r)


def slab_delete(pt, s, rng):
    out = pt.copy()
    total = int(round(s * 0.3 * pt.shape[0]))
    k = rng.integers(1, 4)
    for t in np.array_split(np.arange(total), k):
        if len(t) == 0:
            continue
        ax = rng.integers(0, 3)
        a = rng.integers(0, pt.shape[ax] - len(t))
        sl = [slice(None)] * 3
        sl[ax] = slice(a, a + len(t))
        out[tuple(sl)] = False
    return out


def smooth(pt, s, rng):
    if s == 0:
        return pt
    return ndi.gaussian_filter(pt.astype(np.float32), 0.5 + 3.5 * s) > 0.5


def shift(pt, s, rng):
    d = rng.standard_normal(3)
    d = np.round(d / np.linalg.norm(d) * (4.0 * s)).astype(int)
    out = np.zeros_like(pt)
    src = tuple(slice(max(0, -x), pt.shape[i] - max(0, x)) for i, x in enumerate(d))
    dst = tuple(slice(max(0, x), pt.shape[i] - max(0, -x)) for i, x in enumerate(d))
    out[dst] = pt[src]
    return out


def _blob(shape, frac, rng, sigma=12):
    f = ndi.gaussian_filter(rng.standard_normal(shape, dtype=np.float32), sigma)
    return f > np.quantile(f[::4, ::4, ::4], 1 - frac)


def blob_delete(pt, s, rng):
    return pt & ~_blob(pt.shape, 0.35 * s, rng) if s > 0 else pt


def blob_add(pt, s, rng):
    return pt | _blob(pt.shape, 0.2 * s, rng) if s > 0 else pt


DAMAGES = {
    "cut_cubes": cut_cubes, "cut_balls": cut_balls, "paste_cubes": paste_cubes, "paste_balls": paste_balls,
    "erode": erode, "dilate": dilate, "speckle": speckle, "boundary_noise": boundary_noise,
    "remove_thin": remove_thin, "random_holes": random_holes, "slab_delete": slab_delete, "smooth": smooth,
    "shift": shift, "blob_delete": blob_delete, "blob_add": blob_add,
}


def apply_recipe(pt, recipe, rng):
    m = pt
    for name, s in recipe:
        m = DAMAGES[name](m, s, rng)
    return m


def random_recipe(rng):
    k = rng.integers(1, 4)
    names = rng.choice(list(DAMAGES), size=k, replace=False)
    return [(str(n), float(rng.uniform(0.15, 1.0))) for n in names]


def dice(a, b):
    i = np.count_nonzero(a & b)
    return 2 * i / max(np.count_nonzero(a) + np.count_nonzero(b), 1)
