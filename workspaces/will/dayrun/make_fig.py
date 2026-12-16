# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pillow"]
# ///
"""Results-tab pictures for the day run: one given vesicle mask, its real mistakes, and where it differs from our reference model.
Labelled volume CryoET030 (never trained on), the given mask of the worse tier with the lowest true Dice, the slice where it is most wrong, a 256 px crop.
Run from the repo root: uv run workspaces/will/dayrun/make_fig.py      -> shared/explorer/web/results/day_*.webp"""
import glob, os, sys
import numpy as np, tifffile
from PIL import Image
from scipy import ndimage as ndi

R = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")); sys.path.insert(0, os.path.join(R, "workspaces/will/dayrun/reference"))
from reference_check import ref_agree  # noqa: E402
OUT = os.path.join(R, "shared/explorer/web/results"); D = f"{R}/data/cryoet/CryoET_Synaptic_Vesicle"; c = "CryoET030"
img = tifffile.imread(f"{D}/image/{c}.tiff").astype(np.float32); gt = tifffile.imread(f"{D}/sample_groundtruth/{c}_gt.tiff") > 0
fs = sorted(glob.glob(f"{D}/segmentations/{c}_pred_*.tif")); ms = [tifffile.imread(f) > 0 for f in fs]
dice = [2 * (m & gt).sum() / (m.sum() + gt.sum()) for m in ms]; m = ms[int(np.argmin(dice))]
r = ref_agree(img, m, {}, object="vesicle"); diff = r["map"] > 0
z = int(np.argmax([(m[k] != gt[k]).sum() for k in range(len(m))]))
err = (m[z] != gt[z]).astype(float); cy, cx = ndi.center_of_mass(ndi.uniform_filter(err, 64) == ndi.uniform_filter(err, 64).max())
y0 = int(np.clip(cy - 128, 0, img.shape[1] - 256)); x0 = int(np.clip(cx - 128, 0, img.shape[2] - 256))
crop = lambda a: a[y0:y0 + 256, x0:x0 + 256]
a = crop(img[z]); lo, hi = np.percentile(a, [1, 99]); g = np.repeat((np.clip((a - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)[..., None], 3, -1)


def tint(rgb, mask, col, al=.8):
    o = rgb.astype(np.float32); o[mask] = o[mask] * (1 - al) + np.array(col) * al; return o.astype(np.uint8)


def save(n, rgb):
    im = Image.fromarray(rgb).resize((512, 512), Image.NEAREST); im.save(f"{OUT}/{n}.webp", quality=82); print(n, os.path.getsize(f"{OUT}/{n}.webp") // 1024, "kB")


M, T, Df = crop(m[z]), crop(gt[z]), crop(diff[z])

save("day_wrong", tint(tint(g, M & ~T, (229, 56, 59)), T & ~M, (47, 107, 255)))
save("day_ref", tint(g, Df, (229, 56, 59)))
print("case", c, "slice", z, "true Dice", round(min(dice), 3), "reference Dice", round(r["value"], 3))
