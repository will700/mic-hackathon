"""Shared paths and helpers for the placenta label-free sweep.

LOCKED: WL011 and WL019 (the two volumes with ground truth) are excluded everywhere.
This module never touches data/placenta/Hackathon/sample_groundtruth/.
"""
import os
from pathlib import Path

DATA = Path(os.environ.get("PLACENTA_DIR", "/home/will/code/mic-hackathon/data/placenta/Hackathon"))
CACHE = Path(os.environ.get("SWEEP_CACHE",
             "/tmp/claude-1000/-home-will-code-mic-hackathon/d845d02b-edd8-5420-8d56-4130d3c5ddd7/scratchpad/placenta_cache"))
OUT = Path(__file__).resolve().parent / "out"
LOCKED = {"WL011", "WL019"}
CASES = [f"WL{i:03d}" for i in range(1, 21) if f"WL{i:03d}" not in LOCKED]
assert not (set(CASES) & LOCKED)


def cand_files(case):
    assert case not in LOCKED
    return sorted((DATA / "segmentations").glob(f"{case}_pred_*.tif"))


def load(case):
    """Return (img 256^3 float32, masks bool [n,256,256,256]) in the shuffled anonymous order c0..c9."""
    import numpy as np
    assert case not in LOCKED
    z = np.load(CACHE / f"{case}.npz")
    m = np.unpackbits(z["masks"], axis=-1)[..., :256].astype(bool)
    return z["img"], m
