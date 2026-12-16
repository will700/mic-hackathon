# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "matplotlib", "pandas", "scipy", "scikit-image", "tifffile"]
# ///
"""Visual loop on 3D (vesicles): the worst real model masks (our track 1 models, loop volumes with fold 0-2 only), the slice
with most wrong voxels: image, mask, wrong voxels against the vote (red = extra, blue = missing), and the other masks' disagreement.
usage: uv run visual3d.py ROUND [N]"""
import os, sys, zlib
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import build_tables as B  # noqa
rnd = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 6
M = pd.read_csv(os.path.join(HERE, "..", "design", "masks.csv.gz"))
M = M[M.case.str.startswith("CryoET") & M.true_quality.notna() & (M.recipe != "u2d_3dir")]
M = M[[zlib.crc32(c.encode()) % 5 <= 2 for c in M.case]]
pick = M.sort_values("true_quality").drop_duplicates("case").head(N)
fig, ax = plt.subplots(N, 4, figsize=(16, 3.6 * N))
for r, (_, row) in enumerate(pick.iterrows()):
    img, masks, truth, *_ = B.vol_case(row.case)
    m = next(x["m"] for x in masks if x["mask_id"] == row.mask_id); oth = [x["m"] for x in masks if x["mask_id"] != row.mask_id]
    w = m != truth; z = int(np.argmax(w.reshape(w.shape[0], -1).sum(1)))
    dis = np.mean([o[z] != m[z] for o in oth], 0)
    ax[r, 0].imshow(img[z], cmap="gray"); ax[r, 0].set_title(f"{row.case} slice {z}")
    ax[r, 1].imshow(img[z], cmap="gray"); ax[r, 1].imshow(np.ma.masked_equal(m[z], 0), cmap="spring", alpha=.6); ax[r, 1].set_title(f"{row.recipe}, Dice {row.true_quality:.2f}")
    rgb = np.zeros(m[z].shape + (4,)); rgb[(m[z] > 0) & (truth[z] == 0)] = (1, 0, 0, .9); rgb[(m[z] == 0) & (truth[z] > 0)] = (0, .4, 1, .9)
    ax[r, 2].imshow(img[z], cmap="gray"); ax[r, 2].imshow(rgb); ax[r, 2].set_title("red extra, blue missing (vs vote)")
    ax[r, 3].imshow(dis, cmap="magma", vmin=0, vmax=1); ax[r, 3].set_title("other masks disagree")
    for a in ax[r]: a.axis("off")
    print(row.case, row.recipe, round(row.true_quality, 3), {k: round(row[f"err_{k}"], 3) for k in ("missing", "extra", "thick", "thin", "merged", "split")})
plt.tight_layout(); out = os.path.join(HERE, f"round{rnd}_vesicles.png"); plt.savefig(out, dpi=50); print(out)
