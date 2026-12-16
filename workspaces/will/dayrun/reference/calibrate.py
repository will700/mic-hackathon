# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs", "scikit-learn"]
# ///
"""Calibration for judge_with_reference_accept: the reference's Dice -> chance the mask is not in the worst quarter of given masks.

usage (repo root): uv run workspaces/will/dayrun/reference/calibrate.py     -> reference/calibration.json
Fitted on the given masks of all loop and sealed volumes (truth = vote), with the half-trained reference (e3sub_ens1_dice) as in E12.
quality = isotonic fit of 'not in the worst quarter' on the Dice (a rising step function, stored as points; linear in between). Accept cut-offs per mode = the quality at E12's Dice cut-offs (5, 10, 20% bad among accepted,
cross-fitted result in e12/report_e12.md: vesicles accept 43 / 49 / 65%, placenta 50 / 59 / 77%). Never Reject with one or two 3D masks.
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402

DICE_CUTS = {"vesicle": {"cautious": 0.759, "balanced": 0.754, "lenient": 0.739}, "placenta": {"cautious": 0.814, "balanced": 0.803, "lenient": 0.766}}   # e12
Q = E.truth_table(); X = E.load_checks(); cal = {}
for ds in ["vesicle", "placenta"]:
    D = Q[(Q.dataset == ds) & (Q.source == "given") & Q.part.isin(["loop", "sealed"])].merge(X[["e3sub_ens1_dice"]], left_on="mask_id", right_index=True)
    x = D.e3sub_ens1_dice.to_numpy(); y = (D.quality >= D.quality.quantile(.25)).to_numpy().astype(float)
    from sklearn.isotonic import IsotonicRegression
    iso = IsotonicRegression(y_min=0, y_max=1, out_of_bounds="clip").fit(x, y)
    xs = np.round(iso.X_thresholds_, 4).tolist(); ys = np.round(iso.y_thresholds_, 4).tolist()
    q = lambda d: float(np.interp(d, xs, ys))
    cal[ds] = dict(x=xs, y=ys, dice_cuts=DICE_CUTS[ds], quality_cuts={m: round(q(d), 4) for m, d in DICE_CUTS[ds].items()}, n_masks=len(D), n_volumes=int(D.case.nunique()))
    print(ds, cal[ds]['quality_cuts'], len(xs), 'points')
json.dump(cal, open(os.path.join(HERE, "calibration.json"), "w"), indent=1)
