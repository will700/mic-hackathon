# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "tifffile"]
# ///
"""Downsample each unlocked placenta volume and its 10 candidates to 256^3 (2x2x2 mean; masks: mean >= 0.5).

Candidates are stored in a per-case SHUFFLED order with anonymous ids c0..c9; the mapping to file names is
kept only in a separate json (for bookkeeping, never read by signal code).
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import tifffile

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import CACHE, CASES, DATA, cand_files, LOCKED


def ds2(a):
    a = a.astype(np.float32)
    return a.reshape(256, 2, 256, 2, 256, 2).mean(axis=(1, 3, 5))


def do(case):
    out = CACHE / f"{case}.npz"
    if out.exists():
        return case, "cached"
    img = tifffile.imread(DATA / "image" / f"{case}.tif")
    assert img.shape == (512, 512, 512), img.shape
    img_ds = ds2(img)
    files = cand_files(case)
    rng = np.random.default_rng(1000 + int(case[2:]) * 7919)
    order = rng.permutation(len(files))
    masks, fulls = [], []
    for k in order:
        m = tifffile.imread(files[k]) > 0
        fulls.append(float(m.mean()))
        masks.append(ds2(m) >= 0.5)
    masks = np.stack(masks)
    np.savez(out, img=img_ds.astype(np.float32), masks=np.packbits(masks, axis=-1), n=len(files))
    (CACHE / f"{case}_map.json").write_text(json.dumps({f"c{i}": files[k].name for i, k in enumerate(order)}))
    return case, f"img {img.min():.3f}..{img.max():.3f} fracs {np.round(fulls, 3).tolist()}"


if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True)
    assert not LOCKED & set(CASES)
    with ProcessPoolExecutor(9) as ex:
        for case, msg in ex.map(do, CASES):
            print(case, msg, flush=True)
