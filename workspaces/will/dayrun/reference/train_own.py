# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch", "tifffile", "imagecodecs", "onnx", "onnxruntime", "onnxscript"]
# ///
"""Build a reference for NEW data from your own masks, no labels needed (day run E9: from 2 multi-mask SynapseNet volumes it spots bad single masks at 0.91).

usage (repo root): uv run workspaces/will/dayrun/reference/train_own.py FOLDER NAME [--iters 3000]
FOLDER is in the app's layout: FOLDER/images/<case>.tif(f) and FOLDER/masks/<source>/<case>.tif(f). Every 3D image with 3 or more masks is used; the target
is the per-voxel majority of its masks (binary: anything above 0 is object). Trains the overnight recipe u2d_s0 (2D U-Net, slice by slice) and writes
REF_WEIGHTS/<NAME>_u2d_s0.pt and .onnx (default data/_work/dayrun/reference/). Then: ref_agree(image, mask, ctx, object=NAME).
"""
import argparse, glob, os, sys, time
import numpy as np, tifffile, torch

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/will/overnight/track1"))
import train3d as T  # noqa: E402
W = os.environ.get("REF_WEIGHTS", os.path.join(REPO, "data/_work/dayrun/reference"))


def norm(a):
    lo, hi = np.percentile(a, [1, 99]); return np.clip((a - lo) / (hi - lo + 1e-8), 0, 1).astype(np.float16).astype(np.float32)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("folder"); ap.add_argument("name"); ap.add_argument("--iters", type=int, default=3000); a = ap.parse_args()
    vols = []
    for f in sorted(glob.glob(os.path.join(a.folder, "images", "*.tif*"))):
        case = os.path.basename(f).split(".")[0]
        ms = [tifffile.imread(p) > 0 for p in sorted(glob.glob(os.path.join(a.folder, "masks", "*", case + ".tif*")))]
        if len(ms) < 3: continue
        img = tifffile.imread(f).astype(np.float32)
        if img.ndim != 3: continue
        vols.append((norm(img), np.mean(ms, 0) >= 0.5)); print(case, img.shape, len(ms), "masks", flush=True)
    if not vols: sys.exit("no 3D image with 3 or more masks in " + a.folder)
    R = dict(T.RECIPES["u2d_s0"], iters=a.iters); t0 = time.time(); net = T.train(a.name, R, vols); print(f"trained on {len(vols)} volumes in {time.time() - t0:.0f}s", flush=True)
    net = net.float().cpu().eval(); os.makedirs(W, exist_ok=True)
    torch.save(dict(state=net.state_dict(), recipe="u2d_s0", R=R, dataset=a.name, trained_on=[os.path.abspath(a.folder)]), f"{W}/{a.name}_u2d_s0.pt")
    torch.onnx.export(net, torch.rand(1, 1, 256, 256), f"{W}/{a.name}_u2d_s0.onnx", input_names=["x"], output_names=["logit"], opset_version=17,
                      dynamic_axes={"x": {0: "n", 2: "h", 3: "w"}, "logit": {0: "n", 2: "h", 3: "w"}}, dynamo=False)
    print("wrote", f"{W}/{a.name}_u2d_s0.pt", "and .onnx")
