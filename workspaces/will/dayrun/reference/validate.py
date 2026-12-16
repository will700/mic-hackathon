# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch", "tifffile", "imagecodecs", "pandas"]
# ///
"""Pipeline check for reference_check.ref_agree at full resolution, from the raw files as the app reads them.

usage: uv run validate.py      -> reference/validate.csv
On the 7 labelled volumes (never trained on), one given mask at a time: Spearman inside a volume between ref_agree and the Dice with the
real label. This checks the deployed pipeline (full size, placenta 2x down and back up), not the method: nothing is chosen from it.
Also times one volume of each object.
"""
import glob, os, sys, time
import numpy as np, pandas as pd, tifffile

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from reference_check import ref_agree, REPO  # noqa: E402

SRC = {"vesicle": ("data/cryoet/CryoET_Synaptic_Vesicle", ["CryoET008", "CryoET020", "CryoET024", "CryoET030", "CryoET042"], ".tiff"),
       "placenta": ("data/placenta/Hackathon", ["WL011", "WL019"], ".tif")}
rows = []
for obj, (d, cs, ext) in SRC.items():
    for c in cs:
        img = tifffile.imread(f"{REPO}/{d}/image/{c}{ext}"); gt = tifffile.imread(f"{REPO}/{d}/sample_groundtruth/{c}_gt{ext}") > 0
        ctx = {}; t0 = time.time()
        for f in sorted(glob.glob(f"{REPO}/{d}/segmentations/{c}_pred_*.tif")):
            m = tifffile.imread(f) > 0; r = ref_agree(img, m, ctx, object=obj)
            rows.append(dict(object=obj, case=c, mask=os.path.basename(f), ref_agree=r["value"], true_dice=2 * (m & gt).sum() / (m.sum() + gt.sum()),
                             seconds=time.time() - t0)); t0 = time.time()
        print(c, f"first mask (with the reference) {rows[-len(glob.glob(f'{REPO}/{d}/segmentations/{c}_pred_*.tif'))]['seconds']:.1f}s", flush=True)
D = pd.DataFrame(rows); D.to_csv(os.path.join(HERE, "validate.csv"), index=False)
for (o, c), g in D.groupby(["object", "case"]):
    print(o, c, "spearman", round(g.ref_agree.rank().corr(g.true_dice.rank()), 2), "best picked:", g.true_dice.iloc[g.ref_agree.argmax()].round(3), "best:", g.true_dice.max().round(3))
