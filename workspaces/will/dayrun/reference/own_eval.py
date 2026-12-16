# /// script
# dependencies = ["numpy", "scipy", "onnxruntime", "tifffile", "imagecodecs", "pandas"]
# ///
import sys, glob, numpy as np, pandas as pd, tifffile
sys.path.insert(0, "/home/will/code/mic-hackathon-dayrun/workspaces/will/dayrun/reference")
from reference_check import ref_agree
D = "/home/will/code/mic-hackathon/data/cryoet/CryoET_Synaptic_Vesicle"; rows = []
for c in ["CryoET008", "CryoET020", "CryoET024", "CryoET030", "CryoET042"]:
    img = tifffile.imread(f"{D}/image/{c}.tiff"); gt = tifffile.imread(f"{D}/sample_groundtruth/{c}_gt.tiff") > 0; ctx = {}
    for f in sorted(glob.glob(f"{D}/segmentations/{c}_pred_*.tif")):
        m = tifffile.imread(f) > 0; rows.append(dict(case=c, own=ref_agree(img, m, ctx, object="myves")["value"], true=2 * (m & gt).sum() / (m.sum() + gt.sum())))
R = pd.DataFrame(rows); per = R.groupby("case").apply(lambda d: d.own.rank().corr(d.true.rank()), include_groups=False)
print(per.round(2).to_dict(), "mean", round(per.mean(), 2))
