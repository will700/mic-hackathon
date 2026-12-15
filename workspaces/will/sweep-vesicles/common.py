"""Shared helpers for the vesicle signal sweep. Locked GT cases are excluded here, once.

The sample_groundtruth folder is never read by any script in this folder.
"""
import os, glob, zlib
import numpy as np
import tifffile

ROOT = os.environ.get("CRYO_ROOT", "/home/will/code/mic-hackathon/data/cryoet/CryoET_Synaptic_Vesicle")
LOCKED = {"CryoET008", "CryoET020", "CryoET024", "CryoET030", "CryoET042"}  # never opened, never used
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
os.makedirs(CACHE, exist_ok=True)


def cases():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "image", "*.tiff"))):
        c = os.path.basename(p).split(".")[0]
        if c in LOCKED:
            continue
        out.append(c)
    assert not (set(out) & LOCKED) and len(out) == 42
    return out


def load_image(case):
    assert case not in LOCKED
    return tifffile.imread(os.path.join(ROOT, "image", f"{case}.tiff")).astype(np.float32)


def load_candidates(case, seed=0):
    """Return the 8 masks (bool) in a SHUFFLED order; file names and numbers are dropped."""
    assert case not in LOCKED
    files = sorted(glob.glob(os.path.join(ROOT, "segmentations", f"{case}_pred_*.tif")))
    assert len(files) == 8
    rng = np.random.default_rng(zlib.crc32(f"{case}-{seed}".encode()))
    rng.shuffle(files)
    return [tifffile.imread(f).astype(bool) for f in files]
