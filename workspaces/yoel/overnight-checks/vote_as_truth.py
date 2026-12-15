# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy","tifffile","imagecodecs"]
# ///
"""How close is a vote of the given 3D candidates to the true answer? Labelled volumes only, all vote levels, full resolution for vesicles and
every second voxel for placenta. Run from the repo root: uv run workspaces/yoel/overnight-checks/vote_as_truth.py"""
import glob, numpy as np, tifffile
dice = lambda a, b: 2 * (a & b).sum() / (a.sum() + b.sum())
def run(cases, folder, step):
    for c in cases:
        rd = lambda f: tifffile.imread(f)[::step, ::step, ::step] > 0
        G = rd(glob.glob(f"data/{folder}/*/sample_groundtruth/{c}_gt.tif*")[0]); C = [rd(f) for f in sorted(glob.glob(f"data/{folder}/*/segmentations/{c}_pred_*"))]
        n = sum(x.astype(np.uint8) for x in C); one = [dice(x, G) for x in C]
        print(f"{c:10s} single masks {min(one):.3f} to {max(one):.3f} | vote at k or more: " + " ".join(f"{k}:{dice(n >= k, G):.3f}" for k in range(1, len(C) + 1)), flush=True)
run([f"CryoET{i}" for i in ("008", "020", "024", "030", "042")], "cryoet", 1)
run(["WL011", "WL019"], "placenta", 2)
