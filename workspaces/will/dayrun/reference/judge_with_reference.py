"""The overnight judge (version 5, unchanged) with changes from the day run for ONE or TWO masks: for vesicles and placenta, order, reason
and map come from our trained reference model (reference_check.ref_agree) instead of the one-mask checks; for lamella, only the map and the image-fit
reason come from the lamella reference (order unchanged: loose pieces etc. order one lamella mask better than the reference).

    maskcheck check-judge workspaces/will/dayrun/reference/judge_with_reference.py:judge_with_reference

Why (docs/notes/2026-12-16-day-run-ml-checks.md, brief): one given mask at a time, real labels, order inside a volume 0.66 vesicles and 0.95 / 0.96
placenta, against 0.27 and 0.10 for version 5; two masks: the reference picks the better one (agreement gives both the same number).
Still Review only (no quality): a person decides. Lamella, and 3D with three or more masks: exactly version 5.
Needs the weights in data/_work/dayrun/reference/ (or REF_WEIGHTS) and torch or onnxruntime; a vesicle volume takes 2 to 3 s.
This is a proposal for the judge's owner, not the team's judge.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../overnight/judge")))
import numpy as np  # noqa: E402
import overnight_judge as O  # noqa: E402
from reference_check import ref_agree  # noqa: E402


def _dice(a, b):
    a, b = np.asarray(a) > 0, np.asarray(b) > 0; s = a.sum() + b.sum()
    return float(2 * (a & b).sum() / s) if s else 1.0


def _reference_only(image, masks, object):
    """3D with one or two masks, without running v5's one-mask checks (they no longer order anything here): about 3 s a vesicle volume instead of 25."""
    ctx, results = {}, []
    for i, m in enumerate(masks):
        r = ref_agree(image, m, ctx, object=object); sc = float(min(max(r["value"], 0.0), 1.0))
        dis = None
        if len(masks) == 2:
            d = _dice(m, masks[1 - i]); dis = {"score": d, "reason": f"Overlap {d:.2f} with the other mask (two masks cannot say which is right; the reference decides the order)."}
        results.append({"rank_score": sc, "quality": None, "map": r["map"],
                        "pillars": {"image_fit": {"score": sc, "reason": "Compared with our trained reference model (a model of what this object looks like in such images). " + r["reason"]},
                                    "physics": None, "disagreement": dis}})
    verdict, _ = O._review(object, len(masks), "")
    return {"masks": results, "verdict": verdict, "why": "Ordered by overlap with our trained reference model, which needs no other mask; no promise yet, so a person decides."}


def judge_with_reference(image, masks, object, spacing=None):
    if object in ("vesicle", "placenta") and len(masks) <= 2:
        return _reference_only(image, masks, object)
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
    return out


judge_with_reference.cuts_by = O.overnight_judge.cuts_by
judge_with_reference.placeholder = True   # a proposal until the team agrees


# ---- opt-in: Accept with one or two 3D masks (day run E12). Not the default: the team decides promises.
import json  # noqa: E402
import numpy as np  # noqa: E402
_CAL = json.load(open(os.path.join(HERE, "calibration_loop.json")))   # e17/recalibrate.py: model trained on loop volumes, cut-offs set on the sealed volumes it never saw


def judge_with_reference_accept(image, masks, object, spacing=None):
    """judge_with_reference, plus for vesicles and placenta with one or two masks: quality = calibrated chance the mask is not in the worst quarter of
    given masks (isotonic on the reference's Dice), and Accept when the best mask's Dice with the reference reaches the mode's cut-off. Uses the reference trained on
    loop volumes only, with cut-offs set on the sealed volumes it never saw (E17; cross-fitted E12 with half models: cautious accepts 43% of vesicle / 50% of
    placenta masks with 5 to 6% bad; truth = vote). Never Reject."""
    if object not in ("vesicle", "placenta") or len(masks) >= 3:
        return judge_with_reference(image, masks, object, spacing)
    out = _reference_only(image, masks, object + "@loop")   # the model the cut-offs were set for
    c = _CAL[object]; best = max(r["rank_score"] for r in out["masks"])
    for r in out["masks"]:
        r["quality"] = float(np.clip(np.interp(r["rank_score"], c["x"], c["y"]), 0, 1))
    out["verdict"] = {m: ("accept" if best >= c["dice_cuts"][m] else "review") for m in ("cautious", "balanced", "lenient")}
    out["why"] = (f"Ordered by overlap with our trained reference model, which needs no other mask; accepted from an overlap of {c['dice_cuts']['cautious']} "
                  f"(cautious), {c['dice_cuts']['balanced']} (balanced), {c['dice_cuts']['lenient']} (lenient), else a person decides.")
    return out


judge_with_reference_accept.cuts_by = judge_with_reference.cuts_by
judge_with_reference_accept.placeholder = True
