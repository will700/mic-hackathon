import sys, numpy as np, tifffile
sys.path.insert(0, "workspaces/will/dayrun/reference")
from reference_check import reference
D = "data/cryoet/CryoET_Synaptic_Vesicle"
for c in ["CryoET008", "CryoET020", "CryoET024", "CryoET030", "CryoET042"]:
    img = tifffile.imread(f"{D}/image/{c}.tiff"); gt = tifffile.imread(f"{D}/sample_groundtruth/{c}_gt.tiff") > 0
    r = reference(img, "vesicle"); d = 2 * (r & gt).sum() / (r.sum() + gt.sum())
    print(c, "reference vs true answer: Dice %.3f, precision %.3f, recall %.3f" % (d, (r & gt).sum() / r.sum(), (r & gt).sum() / gt.sum()))
