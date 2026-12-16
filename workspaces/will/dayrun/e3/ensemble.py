# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E3 of the day run: our own trained 3D models as a learned reference for ONE mask (no other given mask needed).

usage: uv run ensemble.py WORKERS lamella|vesicle|placenta|synapse      -> data/_work/dayrun/e3/{case}.json
The overnight run trained 11 models per 3D dataset (8 on SynapseNet) on the OTHER half of the volumes (sealed and labelled volumes:
on half 0), so none saw this volume. Their masks are in data/_work/overnight/t1/masks/.
For a given mask: the reference is all our models. For one of our own masks: all our OTHER models (leave its recipe out).
Checks (higher = better):
  ens_dice  : Dice with the majority of the reference models
  ens_soft  : 1 - mean |mask - share of models that say 'object'|, over voxels where either says object (soft disagreement)
  ens_med   : median Dice with each reference model (robust to a broken model)
Also writes the reference's uncertainty map summary (share of the mask's voxels where the models split 30-70%), ens_unc (lower = worse? no: reported as 1 - share).
"""
import json, os, sys, time
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../e1"))
from sam_checks import volume, cases, lamella, REPO  # noqa: E402

OUT = os.path.join(REPO, "data/_work/dayrun/e3")


def dice(a, b):
    s = a.sum() + b.sum()
    return 2 * (a & b).sum() / s if s else 1.0


def run(args):
    ds, c = args
    out = f"{OUT}/{c}.json"
    if os.path.exists(out): return c, "cached"
    t0 = time.time(); img, masks = (lamella(c) if ds == "lamella" else volume(c, ds)); del img
    if ds == "lamella":
        return c, lam(c, masks, out, t0)
    own = {k: m > 0 for k, (s, m) in masks.items() if s == "track1"}
    res = {}
    for k, (s, m) in masks.items():
        m = m > 0
        ref = [o for kk, o in own.items() if kk != k]
        if len(ref) < 3: continue
        P = np.mean(ref, 0, dtype=np.float32); maj = P >= 0.5; u = m | (P > 0)
        unc = (P > 0.3) & (P < 0.7)
        res[k] = dict(source=s, ens_dice=float(dice(m, maj)), ens_soft=float(1 - np.abs(m - P)[u].mean()) if u.any() else 1.0,
                      ens_med=float(np.median([dice(m, o) for o in ref])), ens_unc=float(1 - (unc & m).sum() / max(m.sum(), 1)))
    os.makedirs(OUT, exist_ok=True); json.dump(dict(case=c, masks=res), open(out + ".tmp", "w")); os.replace(out + ".tmp", out)
    return c, f"{time.time() - t0:.0f}s {len(res)} masks"


def lam(c, masks, out, t0):
    """lamella (claim released by Yoel 16 Dec): our 8 fold models, trained on the corrected masks of the other folds, as reference.
    ens_dice here = pixel agreement with their per-pixel majority label; ens_soft = mean share of models that agree with the mask's label."""
    own = {k: m[0] for k, (s, m) in masks.items() if s == "track1"}
    res = {}
    for k, (s, m) in masks.items():
        m = m[0]; ref = np.stack([o for kk, o in own.items() if kk != k])
        if len(ref) < 3: continue
        cnt = np.stack([(ref == v).sum(0) for v in range(5)]); maj = cnt.argmax(0)
        agree = np.take_along_axis(cnt, m[None].astype(int), 0)[0] / len(ref)
        res[k] = dict(source=s, ens_dice=float((m == maj).mean()), ens_soft=float(agree.mean()),
                      ens_med=float(np.median([(m == o).mean() for o in ref])), ens_unc=float(1 - ((cnt.max(0) / len(ref)) < 0.7)[m != maj].sum() / m.size))
    os.makedirs(OUT, exist_ok=True); json.dump(dict(case=c, masks=res), open(out + ".tmp", "w")); os.replace(out + ".tmp", out)
    return f"{time.time() - t0:.0f}s {len(res)} masks"


if __name__ == "__main__":
    n, ds = int(sys.argv[1]), sys.argv[2]
    with Pool(n) as p:
        for c, s in p.imap_unordered(run, [(ds, c) for c in cases(ds)]):
            print(c, s, flush=True)
