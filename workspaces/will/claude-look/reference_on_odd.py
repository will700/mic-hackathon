# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""WL006 and WL007: what does a reference model that never saw them mark?   usage: uv run reference_on_odd.py reference_on_odd.json
The model is the day run's loop reference (placenta@loop, workspaces/will/dayrun/reference/): a 2D U-Net trained on the vote of the given masks
of 11 other volumes. WL011, WL019 (labelled), WL013 and WL015 (ordinary) are controls. Needs the weights in data/_work/dayrun/reference/."""
import sys, glob, re, json, numpy as np, tifffile
import os; REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')); sys.path.insert(0, f'{REPO}/workspaces/will/dayrun/reference')
from reference_check import reference
R=f'{REPO}/data/placenta/Hackathon'; out={}
for c in ['WL006','WL007','WL011','WL019','WL013','WL015']:
    img=tifffile.imread(f'{R}/image/{c}.tif'); ref=reference(img,'placenta@loop')>0
    f=sorted(glob.glob(f'{R}/segmentations/{c}_pred_*.tif')); ids=[re.search(r'_pred_(\d+)',x)[1] for x in f]
    rows=[]
    for x,i in zip(f,ids):
        m=tifffile.imread(x)>0; rows.append((i, float(m.mean()), float(2*(m&ref).sum()/(m.sum()+ref.sum()))))
    print(c, 'reference marks %.3f of the block'%ref.mean(), flush=True)
    for i,s,d in sorted(rows,key=lambda r:-r[2]): print('   %s share %.3f dice with reference %.3f'%(i,s,d))
    out[c]=dict(ref_share=float(ref.mean()), masks=rows)
json.dump(out,open(sys.argv[1],'w'),indent=1)
