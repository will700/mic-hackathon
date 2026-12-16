"""The overnight judge (version 5, unchanged) with one change from the day run: for vesicles and placenta with ONE or TWO masks, order, reason
and map come from our trained reference model (reference_check.ref_agree) instead of the one-mask checks.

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
    if object not in ("vesicle", "placenta") or len(masks) >= 3:
        return out
    ctx = {}
    for m, res in zip(masks, out["masks"]):
        r = ref_agree(image, m, ctx, object=object)
        res["rank_score"] = float(min(max(r["value"], 0.0), 1.0))
        res["pillars"]["image_fit"] = {"score": res["rank_score"], "reason": "Compared with our trained reference model (a model of what this object looks like in such images). " + r["reason"]}
        res["map"] = r["map"]
    out["why"] = "Ordered by overlap with our trained reference model, which needs no other mask; no promise yet, so a person decides."
    return out


judge_with_reference.cuts_by = O.overnight_judge.cuts_by
judge_with_reference.placeholder = True   # a proposal until the team agrees
