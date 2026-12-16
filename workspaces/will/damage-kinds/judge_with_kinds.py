"""The overnight judge (version 5, unchanged) plus one sentence for placenta with three or more masks: the KIND of damage in each mask
(thinner at the edges, small holes, chunks missing, wider at the edges, blobs added, loose specks), read from the vote of the other masks.

    maskcheck check-judge workspaces/will/damage-kinds/judge_with_kinds.py:judge_with_kinds --object placenta

Order, scores, map and verdict are exactly version 5's; only the disagreement reason gains the sentence. Everything else (lamella, vesicles,
one or two masks) is version 5. Why and how well: README.md here. A proposal for the team, not the team's judge.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../overnight/judge")))
import numpy as np  # noqa: E402
import overnight_judge as O  # noqa: E402
from damage_kinds import damage_kinds  # noqa: E402


def judge_with_kinds(image, masks, object, spacing=None):
    out = O.overnight_judge(image, masks, object, spacing)
    if object == "placenta" and len(masks) >= 3 and np.asarray(masks[0]).ndim == 3:
        ms = [O._prep_mask(m, O.CFG[object]["down"], True) > 0 for m in masks]
        for i, r in enumerate(out["masks"]):
            k = damage_kinds(ms[i], [o for j, o in enumerate(ms) if j != i])
            d = r["pillars"]["disagreement"]; d["reason"] = d["reason"] + " " + k["reason"][0].upper() + k["reason"][1:] + "."
    return out


judge_with_kinds.cuts_by = O.overnight_judge.cuts_by
judge_with_kinds.placeholder = True   # a proposal until the team agrees
