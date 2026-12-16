# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E3 for the app: does a small reference keep the gain? Recipes fixed before looking: one 2D model (u2d_s0); three (u2d_s0, u2d_s1, u3d_s0).

usage: uv run subsets.py WORKERS vesicle|placenta|synapse     -> data/_work/dayrun/e3sub/{case}.json   (checks ens1_dice, ens3_dice, ens3_prob)
ens3_prob: soft Dice of the mask with the mean probability of the three models (probabilities saved overnight as uint8).
A mask from one of the reference recipes is compared with the reference minus its own recipe.
"""
import json, os, sys, time
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../e1"))
from sam_checks import volume, cases, REPO, W  # noqa: E402

OUT = os.path.join(REPO, "data/_work/dayrun/e3sub"); ONE = ["u2d_s0"]; THREE = ["u2d_s0", "u2d_s1", "u3d_s0"]
T1 = json.load(open(f"{W}/t1/split.json"))


def dice(a, b):
    s = a.sum() + b.sum()
    return float(2 * (a & b).sum() / s) if s else 1.0


def run(args):
    ds, c = args
    out = f"{OUT}/{c}.json"
    if os.path.exists(out): return c, "cached"
    t0 = time.time(); img, masks = volume(c, ds); del img
    info = T1[c]; h = 1 - info["half"] if info["part"] == "loop" else 0
    prob = {r: np.load(f"{W}/t1/masks/{c}__{r}__h{h}.npz")["prob"].astype(np.float32) / 255 for r in THREE}
    res = {}
    for k, (s, m) in masks.items():
        m = m > 0; r = k.split("/")[1]
        ref1 = [x for x in ONE if x != r] or ["u2d_s1"]; ref3 = [x for x in THREE if x != r]
        P = np.mean([prob[x] for x in ref3], 0) if all(x in prob for x in ref3) else None
        r1 = masks.get(f"{c}/{ref1[0]}"); maj3 = np.mean([masks[f"{c}/{x}"][1] > 0 for x in ref3], 0) >= 0.5
        res[k] = dict(source=s, ens1_dice=dice(m, r1[1] > 0) if r1 is not None else None, ens3_dice=dice(m, maj3),
                      ens3_prob=float(2 * (m * P).sum() / (m.sum() + P.sum())) if P is not None else None)
    os.makedirs(OUT, exist_ok=True); json.dump(dict(case=c, masks=res), open(out + ".tmp", "w")); os.replace(out + ".tmp", out)
    return c, f"{time.time() - t0:.0f}s"


if __name__ == "__main__":
    n, ds = int(sys.argv[1]), sys.argv[2]
    with Pool(n) as p:
        for c, s in p.imap_unordered(run, [(ds, c) for c in cases(ds)]):
            print(c, s, flush=True)
