# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "tifffile", "imagecodecs", "pillow"]
# ///
"""Pictures for the explorer's Task tab: one slice of a vesicle volume and one of a placenta volume, each with
every candidate mask and the true answer. Writes data/_web/task/. Run from shared/explorer: uv run prep/task.py [--force] (after prep/fibsem.py)"""
import json
import sys
from pathlib import Path

import numpy as np
import tifffile
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data"
OUT = DATA / "_web" / "task"
SETS = {
    # id: (folder, case with a known answer, image suffix)
    "cryoet": (DATA / "cryoet" / "CryoET_Synaptic_Vesicle", "CryoET008", ".tiff"),
    "placenta": (DATA / "placenta" / "Hackathon", "WL011", ".tif"),
}


def page(path, z=None):
    """The whole volume (z=None) or one slice, reading only that page when the file is one page per slice."""
    with tifffile.TiffFile(path) as t:
        if z is not None and len(t.pages) > 1:
            return t.pages[z].asarray()
        a = t.asarray()
    return a if z is None else a[z]


def to_u8(a):
    lo, hi = np.percentile(a, [1, 99])
    return (np.clip((a - lo) / (hi - lo + 1e-9), 0, 1) * 255).astype(np.uint8)


def main():
    force = "--force" in sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {}
    for sid, (folder, case, ext) in SETS.items():
        d = OUT / sid
        if (d / "meta.json").exists() and not force:
            meta[sid] = json.loads((d / "meta.json").read_text())
            print(f"{sid}: exists, skipping")
            continue
        d.mkdir(exist_ok=True)
        gt = page(folder / "sample_groundtruth" / f"{case}_gt{ext}")
        z = int(np.argmax((np.asarray(gt) > 0).reshape(gt.shape[0], -1).sum(1)))  # slice with the most structure
        Image.fromarray(to_u8(page(folder / "image" / f"{case}{ext}", z))).save(d / "image.webp", quality=82)
        Image.fromarray(((np.asarray(gt[z]) > 0) * 255).astype(np.uint8)).save(d / "truth.png", optimize=True)
        preds = sorted((folder / "segmentations").glob(f"{case}_pred_*"))
        names = []
        for i, p in enumerate(preds):
            Image.fromarray(((page(p, z) > 0) * 255).astype(np.uint8)).save(d / f"pred_{i}.png", optimize=True)
            names.append(p.stem.split("_pred_")[1])
            print(f"{sid}: {case} slice {z}, candidate {i + 1}/{len(preds)}")
        m = {"case": case, "slice": int(z), "depth": int(gt.shape[0]), "size": list(gt.shape[1:]), "preds": names}
        (d / "meta.json").write_text(json.dumps(m))
        meta[sid] = m
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
