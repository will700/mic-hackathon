"""The overnight judge (version 5, unchanged) with changes from the day run for ONE or TWO masks: for vesicles and placenta, order, reason
and map come from our trained reference model (reference_check.ref_agree) instead of the one-mask checks; for lamella, only the map and the image-fit
reason come from the lamella reference (order unchanged: loose pieces etc. order one lamella mask better than the reference).

    maskcheck check-judge workspaces/will/dayrun/reference/judge_with_reference.py:judge_with_reference

Why (docs/notes/2026-12-16-day-run-ml-checks.md, brief): one given mask at a time, real labels, order inside a volume 0.66 vesicles and 0.95 / 0.96
placenta, against 0.27 and 0.10 for version 5; two masks: the reference picks the better one (agreement gives both the same number).
Still Review only (no quality): a person decides. Lamella, and 3D with three or more masks: exactly version 5.
Needs the weights in data/_work/dayrun/reference/ (or REF_WEIGHTS) and torch; a vesicle volume takes about 3 s on a GPU.
This is a proposal for the judge's owner, not the team's judge.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../overnight/judge")))
import overnight_judge as O  # noqa: E402
from reference_check import ref_agree  # noqa: E402


def judge_with_reference(image, masks, object, spacing=None):
    out = O.overnight_judge(image, masks, object, spacing)
    if len(masks) >= 3:
        return out
    ctx = {}
    if object == "lamella":   # keep v5's order (loose pieces etc.), but mark places from the reference: 80% of wrong pixels in 10% of the image (E6c)
        for m, res in zip(masks, out["masks"]):
            r = ref_agree(image, m, ctx, object="lamella"); res["map"] = r["map"]
            res["pillars"]["image_fit"] = {"score": float(res["pillars"]["image_fit"]["score"]) if res["pillars"].get("image_fit") else float(r["value"]),
                                           "reason": r["reason"]}
        return out
    for m, res in zip(masks, out["masks"]):
        r = ref_agree(image, m, ctx, object=object)
        res["rank_score"] = float(min(max(r["value"], 0.0), 1.0))
        res["pillars"]["image_fit"] = {"score": res["rank_score"], "reason": "Compared with our trained reference model (a model of what this object looks like in such images). " + r["reason"]}
        res["map"] = r["map"]
    out["why"] = "Ordered by overlap with our trained reference model, which needs no other mask; no promise yet, so a person decides."
    return out


judge_with_reference.cuts_by = O.overnight_judge.cuts_by
judge_with_reference.placeholder = True   # a proposal until the team agrees


# ---- opt-in: Accept with one or two 3D masks (day run E12). Not the default: the team decides promises.
import json  # noqa: E402
import numpy as np  # noqa: E402
_CAL = json.load(open(os.path.join(HERE, "calibration.json")))   # calibrate.py: isotonic chance and E12's Dice cut-offs, per object


def judge_with_reference_accept(image, masks, object, spacing=None):
    """judge_with_reference, plus for vesicles and placenta with one or two masks: quality = calibrated chance the mask is not in the worst quarter of
    given masks (isotonic on the reference's Dice), and Accept when the best mask's Dice with the reference reaches the mode's cut-off (E12, cross-fitted:
    cautious accepts 43% of vesicle / 50% of placenta masks with 5 to 6% bad among them; truth = vote). Never Reject."""
    out = judge_with_reference(image, masks, object, spacing)
    if object not in ("vesicle", "placenta") or len(masks) >= 3:
        return out
    c = _CAL[object]; best = max(r["rank_score"] for r in out["masks"])
    for r in out["masks"]:
        r["quality"] = float(np.clip(np.interp(r["rank_score"], c["x"], c["y"]), 0, 1))
    out["verdict"] = {m: ("accept" if best >= c["dice_cuts"][m] else "review") for m in ("cautious", "balanced", "lenient")}
    out["why"] = (f"Ordered by overlap with our trained reference model, which needs no other mask; accepted from an overlap of {c['dice_cuts']['cautious']} "
                  f"(cautious), {c['dice_cuts']['balanced']} (balanced), {c['dice_cuts']['lenient']} (lenient), else a person decides.")
    return out


judge_with_reference_accept.cuts_by = judge_with_reference.cuts_by
judge_with_reference_accept.placeholder = True
