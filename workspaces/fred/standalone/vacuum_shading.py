"""How much does brightness slope across the vacuum in each dev image? Makes vacuum_shading.csv (about 30 s).

vac_shade = 5th to 95th percentile range of a gently curved surface fitted to the vacuum pixels, on a 0 to 1 scale.
It uses slot A's mask to find the vacuum, whoever made it, so a bad slot A mask gives a misleading number.
per_class_followup.py and vacuum_failures.py take the CSV as their argument."""
import numpy as np
import pandas as pd
from scipy import ndimage as ndi
from per_class import DEV, HERE, SEQ, read, rows

y, x = np.mgrid[0:512, 0:768]
y, x = y / 256 - 1, x / 384 - 1
P = np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], -1)
out = []
for i in DEV:
    a = read(rows[i]["image"]).astype(np.float32)
    lo, hi = np.percentile(a, [1, 99])
    a = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1).reshape(512, 2, 768, 2).mean((1, 3))
    m = ndi.binary_erosion(read(rows[i]["label_A"])[::2, ::2] == 4, iterations=4)
    fit = P[m] @ np.linalg.lstsq(P[m], a[m], rcond=None)[0] if m.sum() > 3000 else [np.nan]
    out.append(dict(image=i, seq=SEQ[i], vac_px=m.sum(), vac_shade=np.subtract(*np.percentile(fit, [95, 5]))))
pd.DataFrame(out).sort_values("vac_shade", ascending=False).to_csv(HERE / "vacuum_shading.csv", index=False, float_format="%.6g")
