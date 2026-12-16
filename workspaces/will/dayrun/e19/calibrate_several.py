# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs", "scikit-learn"]
# ///
"""For judge_with_reference_accept with three or more 3D masks: isotonic chance that a given mask is not in the worst quarter, from its median Dice with the
other given masks (all given masks of loop + sealed volumes; truth = vote), and the Accept floor on the top mask's agreement (E19: the lowest top agreement seen).
Placenta at half size, as pairs.py measured it. Adds 'several' to reference/calibration_loop.json. usage: uv run calibrate_several.py"""
import glob, json, os, sys
import numpy as np, pandas as pd
from sklearn.isotonic import IsotonicRegression
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402
Q = E.truth_table().set_index("mask_id"); F = os.path.join(HERE, "../reference/calibration_loop.json"); cal = json.load(open(F))
for ds in ["vesicle", "placenta"]:
    P = [json.load(open(f)) for f in sorted(glob.glob(f"{E.DW}/pairs/*.json"))]
    P = [p for p in P if Q.loc[p["masks"][0], "dataset"] == ds and Q.loc[p["masks"][0], "part"] in ("loop", "sealed")]
    cut = Q[(Q.dataset == ds) & (Q.source == "given") & Q.part.isin(["loop", "sealed"])].quality.quantile(.25); x, y, tops = [], [], []
    for p in P:
        D = np.array(p["dice"]); ag = [float(np.median([D[a, b] for b in range(len(D)) if b != a])) for a in range(len(D))]
        x += ag; y += [float(Q.loc[k, "quality"] >= cut) for k in p["masks"]]; tops.append(max(ag))
    iso = IsotonicRegression(y_min=0, y_max=1, out_of_bounds="clip").fit(x, y)
    cal[ds]["several"] = dict(x=np.round(iso.X_thresholds_, 4).tolist(), y=np.round(iso.y_thresholds_, 4).tolist(), accept_floor=round(min(tops), 3), n_volumes=len(P))
    print(ds, "floor", round(min(tops), 3), "quality at floor", round(float(np.interp(min(tops), iso.X_thresholds_, iso.y_thresholds_)), 3))
json.dump(cal, open(F, "w"), indent=1)
