# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs"]
# ///
"""Do the 3D candidates' errors depend on image conditions? Labelled volumes only (5 vesicle tomograms, 2 placenta
volumes): this is scoring, not a search, so it follows the evaluation rules in AGENTS.md.

For each candidate: misses (truth voxels the candidate leaves out) and additions (candidate voxels outside the truth).
Misses are binned inside the truth, additions inside the non-truth voxels, by:
  bright    local mean grey (sigma 2), per-volume deciles      low = dark / shadow
  contrast  local std (sigma 2), per-volume deciles            low = flat / washed out
  z         slice position, 10 equal bins                      ends = top/bottom of the stack (missing wedge, beam)
  edge      in-plane distance to the volume side, px bins
  depth     distance from the truth's surface, px bins         0-1 = border jitter
'shared' = voxels where at least half the candidates are wrong the same way.
Writes data/_work/conditions/<set>.json; then summarise with score_3d.py.
Usage: uv run conditions_3d.py vesicles|placenta
"""
import glob, json, sys
from pathlib import Path
import numpy as np, tifffile
from scipy import ndimage as ndi

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
OUT = ROOT / "data" / "_work" / "conditions"; OUT.mkdir(parents=True, exist_ok=True)
SETS = {
    "vesicles": (ROOT / "data/cryoet/CryoET_Synaptic_Vesicle", ["CryoET008", "CryoET020", "CryoET024", "CryoET030", "CryoET042"],
                 "image/{}.tiff", "sample_groundtruth/{}_gt.tiff"),
    "placenta": (ROOT / "data/placenta/Hackathon", ["WL011", "WL019"], "image/{}.tif", "sample_groundtruth/{}_gt.tif"),
}


def bins_of(v, kind, n):
    if isinstance(kind, str):
        e = np.quantile(v, np.linspace(0, 1, 11)); e[-1] += 1e-6
    else:
        e = np.asarray(kind, float)
    return np.clip(np.searchsorted(e, v, side="right") - 1, 0, len(e) - 2), len(e) - 1


def tally(err, sel, F):
    out = {}
    for name, (vals, kind) in F.items():
        b, nb = bins_of(vals[sel], kind, 10)
        out[name] = {"n": np.bincount(b, minlength=nb).tolist(),
                     "e": np.bincount(b, weights=err[sel].astype(float), minlength=nb).tolist()}
    return out


def run(case, base, img_t, gt_t):
    I = tifffile.imread(base / img_t.format(case)).astype(np.float32)
    G = tifffile.imread(base / gt_t.format(case)).astype(bool)
    C = [tifffile.imread(f).astype(bool) for f in sorted(glob.glob(str(base / "segmentations" / f"{case}_pred_*.tif")))]
    I = (I - I.mean()) / (I.std() + 1e-6)
    mu = ndi.gaussian_filter(I, 2)
    sd = np.sqrt(np.maximum(ndi.gaussian_filter(I * I, 2) - mu * mu, 0))
    Z, H, W = I.shape
    zz = np.broadcast_to((np.arange(Z) / Z)[:, None, None], I.shape)
    yy, xx = np.mgrid[:H, :W]
    edge = np.broadcast_to(np.minimum.reduce([yy, xx, H - 1 - yy, W - 1 - xx])[None], I.shape).astype(np.float32)
    surf = G ^ ndi.binary_erosion(G)
    depth = ndi.distance_transform_edt(~surf).astype(np.float32)
    F = {"bright": (mu, "dec"), "contrast": (sd, "dec"), "z": (zz, np.linspace(0, 1, 11)),
         "edge": (edge, [0, 8, 16, 32, 64, 128, 1e9]), "depth": (depth, [0, 1.5, 3, 5, 10, 20, 1e9])}
    res = {"case": case, "shape": list(I.shape), "cands": []}
    miss_all = np.zeros(I.shape, np.int16); add_all = np.zeros(I.shape, np.int16)
    for k, c in enumerate(C):
        miss = G & ~c; add = c & ~G
        miss_all += miss; add_all += add
        res["cands"].append({"dice": float(2 * (G & c).sum() / (G.sum() + c.sum())),
                             "miss": tally(miss, G, F), "add": tally(add, ~G, F)})
    h = len(C) / 2
    res["shared"] = {"miss": tally(miss_all >= h, G, F), "add": tally(add_all >= h, ~G, F)}
    return res


if __name__ == "__main__":
    s = sys.argv[1]
    base, cases, it, gt = SETS[s]
    allres = []
    for c in cases:
        allres.append(run(c, base, it, gt)); print(c, "done", flush=True)
    json.dump(allres, open(OUT / f"{s}.json", "w"))
