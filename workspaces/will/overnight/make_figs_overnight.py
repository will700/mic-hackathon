# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pillow", "scikit-image", "pandas"]
# ///
"""Pictures for the explorer's Results tab, overnight section (written to shared/explorer/web/results/on_*.webp).
Loop volumes only. Run from the repo root: uv run workspaces/will/overnight/make_figs_overnight.py"""
import os, sys
from pathlib import Path
import numpy as np
R = Path.cwd(); sys.path.insert(0, str(R / "workspaces/will/results-figs")); sys.path.insert(0, str(R / "workspaces/will/overnight"))
from make_figs import grey, tint, outline, save, TRUTH  # noqa
import build_tables as B  # noqa


def crop(a, y, x, s=256): return a[y:y + s, x:x + s]


# 1-2: a real model's vesicle mistakes (our 3D model trained on 2 volumes), loop volume CryoET016
img, masks, truth, *_ = B.vol_case("CryoET016")
m = next(x["m"] for x in masks if x["recipe"] == "u3d_few"); oth = [x["m"] for x in masks if x["recipe"] != "u3d_few"]
z = int(np.argmax((m != truth).reshape(m.shape[0], -1).sum(1)))
w = (m[z] != truth[z]); ys, xs = np.nonzero(w); y0 = int(np.clip(np.median(ys) - 128, 0, img.shape[1] - 256)); x0 = int(np.clip(np.median(xs) - 128, 0, img.shape[2] - 256))
I = crop(img[z], y0, x0); M_ = crop(m[z] > 0, y0, x0); T_ = crop(truth[z] > 0, y0, x0)
g = grey(I)
save("on_mistakes", outline(tint(tint(g, M_ & ~T_, (229, 56, 59), .85), T_ & ~M_, TRUTH, .85), M_, (245, 166, 35)), 2)
dis = crop(np.mean([o[z] != m[z] for o in oth], 0), y0, x0)
save("on_agree", tint(g, dis >= 0.5, (229, 56, 59), .8), 2)
# 3: SynapseNet (another microscope, real labels): the failed half-resolution model against the real answer
c = next(k for k, v in B.T1.items() if v["dataset"] == "syn" and v["part"] == "loop")
img, masks, truth, *_ = B.vol_case(c)
m = next(x["m"] for x in masks if x["recipe"] == "u2d_lowres")
z = img.shape[0] // 2
I = crop(img[z], 60, 60); M_ = crop(m[z] > 0, 60, 60); T_ = crop(truth[z] > 0, 60, 60)
save("on_synapse", outline(tint(grey(I), M_, (229, 56, 59), .45), T_, TRUTH), 2)
print("case", c)
