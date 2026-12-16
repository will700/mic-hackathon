"""Pairwise Dice between the given masks of the 7 labelled 3D volumes, read straight from the zips. Placenta at half size per axis.
usage: python pairs_3d.py <repo data folder>   -> pairs_3d.csv (case, a, b, dice)
"""
import io, sys, zipfile, itertools
from pathlib import Path
import numpy as np, pandas as pd, tifffile
DATA = Path(sys.argv[1])
SRC = {"vesicle": (DATA / "cryoet/CryoET_Synaptic_Vesicle.zip", "CryoET_Synaptic_Vesicle/segmentations/", ["CryoET008", "CryoET020", "CryoET024", "CryoET030", "CryoET042"], 1),
       "placenta": (DATA / "placenta/dataset.zip", "Hackathon/segmentations/", ["WL011", "WL019"], 2)}
rows = []
for obj, (zp, pre, cases, s) in SRC.items():
    z = zipfile.ZipFile(zp)
    names = z.namelist()
    for c in cases:
        fs = sorted(n for n in names if n.startswith(pre + c + "_pred_"))
        M = {}
        for f in fs:
            m = tifffile.imread(io.BytesIO(z.read(f))) > 0
            M[f.rsplit("/", 1)[1]] = np.ascontiguousarray(m[::s, ::s, ::s])
        for a, b in itertools.combinations(M, 2):
            i = np.count_nonzero(M[a] & M[b]); rows.append(dict(object=obj, case=c, a=a, b=b, dice=2 * i / (M[a].sum() + M[b].sum())))
        print(c, len(M), "masks", flush=True)
        del M
pd.DataFrame(rows).to_csv(Path(__file__).with_name("pairs_3d.csv"), index=False)
