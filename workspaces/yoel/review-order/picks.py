# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "scikit-image", "tifffile", "imagecodecs", "pillow"]
# ///
"""Which mask the app's judge puts first now, and its verdict, for each cached image (cache.py). Run from the repo root."""
import sys; sys.path.insert(0,'shared/app')
import numpy as np, glob, json, pathlib
from mask_inbox.judge import built_in_judge as J
out={}
for f in sorted(glob.glob('data/_work/review_order/cache/*.npz')):
    z=np.load(f); s=J(z['img'],[x for x in z['m']],'lamella'); out[pathlib.Path(f).stem]=dict(best=int(np.argmax([m['rank_score'] for m in s['masks']])),verdict=s['verdict']['balanced'],quality=[m['quality'] for m in s['masks']],old=int(z['best']),oldv=str(z['verdict']))
json.dump(out,open('data/_work/review_order/picks.json','w'))
v=list(out.values()); print(len(v),'top changed',sum(a['best']!=a['old'] for a in v),{k:sum(a['verdict']==k for a in v) for k in ('accept','review','reject')},{k:sum(a['oldv']==k for a in v) for k in ('accept','review','reject')})
