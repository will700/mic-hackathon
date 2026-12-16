# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E5 input: per 3D volume, the Dice of every given mask with every other given mask and with the majority of our models.

usage: uv run pairs.py WORKERS vesicle|placenta        -> data/_work/dayrun/pairs/{case}.json  (no truth read)
So the analysis can try any number of given masks (1, 2, 3, all) with and without our models' consensus as one more 'other mask'.
"""
import json, os, sys, time
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../e1"))
from sam_checks import volume, cases, REPO  # noqa: E402

OUT = os.path.join(REPO, "data/_work/dayrun/pairs")


def dice(a, b):
    s = a.sum() + b.sum()
    return float(2 * (a & b).sum() / s) if s else 1.0


def run(args):
    ds, c = args
    out = f"{OUT}/{c}.json"
    if os.path.exists(out): return c, "cached"
    t0 = time.time(); img, masks = volume(c, ds); del img
    own = [m > 0 for k, (s, m) in masks.items() if s == "track1"]
    maj = np.mean(own, 0) >= 0.5
    G = {k: m > 0 for k, (s, m) in masks.items() if s == "given"}; ks = sorted(G)
    M = [[dice(G[a], G[b]) for b in ks] for a in ks]
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(case=c, masks=ks, dice=M, ens=[dice(G[a], maj) for a in ks]), open(out + ".tmp", "w")); os.replace(out + ".tmp", out)
    return c, f"{time.time() - t0:.0f}s"


if __name__ == "__main__":
    n, ds = int(sys.argv[1]), sys.argv[2]
    with Pool(n) as p:
        for c, s in p.imap_unordered(run, [(ds, c) for c in cases(ds)]):
            print(c, s, flush=True)
