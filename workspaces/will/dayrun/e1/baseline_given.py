# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "scikit-image", "pandas", "tifffile", "imagecodecs", "torch"]
# ///
"""Bars for the day run on the GIVEN 3D candidates: the overnight one-mask checks (techniques.py, unchanged) and plain agreement
(median Dice with the other given masks), per given mask. The overnight tables only hold our own model masks for 3D.

usage: uv run baseline_given.py WORKERS vesicle|placenta     -> data/_work/dayrun/base/{case}.json   (no truth read here)
"""
import glob, json, os, sys, time, zlib
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/will/overnight"))
import techniques as T  # noqa: E402
sys.path.insert(0, HERE)
from sam_checks import volume, cases  # noqa: E402

OUT = os.path.join(REPO, "data/_work/dayrun/base")
CFG = {"vesicle": dict(fg=[1], frag=[1], spacing=(2, 1, 1)), "placenta": dict(fg=[1], frag=[1], spacing=(1, 1, 1))}


def dice(a, b):
    a, b = a > 0, b > 0; s = a.sum() + b.sum()
    return 2 * (a & b).sum() / s if s else 1.0


def run(args):
    ds, c = args
    out = f"{OUT}/{c}.json"
    if os.path.exists(out): return c, "cached"
    t0 = time.time(); img, masks = volume(c, ds)
    masks = {k: m for k, (s, m) in masks.items() if s == "given"}
    cfg = CFG[ds]; ctx = T.features(img, cfg["spacing"]); rng = np.random.default_rng(zlib.crc32(c.encode()))
    res = {}
    for k, m in masks.items():
        r = {}
        for tn in T.ONE:
            try:
                v = T.FUN[tn](img, m, ctx, fg=cfg["frag"] if tn == "shape_frag" else cfg["fg"], spacing=cfg["spacing"], rng=rng, layer=None)
                r[tn] = None if v is None else float(v["value"])
            except Exception as ex:  # noqa
                r[tn] = None
        r["agree_median"] = float(np.median([dice(m, o) for kk, o in masks.items() if kk != k]))
        res[k] = r
    os.makedirs(OUT, exist_ok=True); json.dump(res, open(out + ".tmp", "w")); os.replace(out + ".tmp", out)
    return c, f"{time.time() - t0:.0f}s"


if __name__ == "__main__":
    n, ds = int(sys.argv[1]), sys.argv[2]
    with Pool(n) as p:
        for c, s in p.imap_unordered(run, [(ds, c) for c in cases(ds)]):
            print(c, s, flush=True)
