"""A judge for an object nobody described (day run E27, test queue general-judge-unchanged-on-outside-data). No numbers fitted per object; always Review.

  3+ masks: order by median overlap with the other masks (agree_median), map = where the others disagree.
  1-2 masks: order by the mean of exp(shape_frag) (1 / (1 + loose pieces per 10^4 px)) and clip(fit_edge, 0, 1) (borders on the image's real edges);
             map = loose pieces and borders on weak edges.
Masks: 0 is background; every other value is a class (binary masks work as they are). Works at the size given (downsample big volumes first).
Evidence (E27, real labels where named): spots the worst quarter of real model masks from one mask at 0.91 SynapseNet, 0.75 mitochondria, 0.88 lamella,
0.89 placenta, 0.91 vesicles; with all masks 0.97, 0.83, 0.84, 0.98, 0.97. On the masks we were GIVEN, one 3D mask at a time it is at luck (vesicles 0.49,
placenta 0.65: their damage has clean shapes and borders), lamella 0.84. So: several masks, trust it; one mask, it catches broken shapes, not subtle ones.
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/will/overnight"))
import techniques as T  # noqa: E402


def judge_general(image, masks, object=None, spacing=None):
    img = np.asarray(image, np.float32)
    if img.ndim == 3 and img.shape[-1] in (3, 4) and np.asarray(masks[0]).ndim == 2: img = img[..., 0]
    ms = [np.asarray(m) for m in masks]; n = len(ms)
    classes = sorted(set(np.unique(np.concatenate([np.unique(m) for m in ms])).tolist()) - {0}) or [1]
    sp = spacing if spacing is not None else (1,) * img.ndim
    res = []
    if n >= 3:
        for i, m in enumerate(ms):
            r = T.agree_median(img, m, {}, others=[o for j, o in enumerate(ms) if j != i], classes=classes)
            res.append({"rank_score": float(np.clip(r["value"], 0, 1)), "quality": None, "map": r["map"],
                        "pillars": {"image_fit": None, "physics": None, "disagreement": {"score": float(r["value"]), "reason": f"Median overlap {r['value']:.2f} with the other {n - 1} masks."}}})
        why = f"{n} masks of an object we have no settings for: ordered by agreement; no promise, so a person decides."
    else:
        ctx = T.features(img, sp)
        for m in ms:
            fr = T.shape_frag(img, m, ctx, fg=classes); ed = T.fit_edge(img, m, ctx)
            s = float((np.exp(fr["value"]) + np.clip(ed["value"], 0, 1)) / 2)
            mp = np.maximum(fr["map"], ed["map"] if ed["map"] is not None else 0).astype(np.float32)
            res.append({"rank_score": s, "quality": None, "map": mp,
                        "pillars": {"image_fit": {"score": float(np.clip(ed["value"], 0, 1)), "reason": "Borders " + ed["reason"].replace("borders ", "") + "."},
                                    "physics": {"score": float(np.exp(fr["value"])), "reason": fr["reason"].capitalize() + "."},
                                    "disagreement": None}})
        why = f"{n} mask{'s' if n > 1 else ''} of an object we have no settings for: ordered by loose pieces and borders on real edges; no promise, so a person decides."
    return {"masks": res, "verdict": {m: "review" for m in ("cautious", "balanced", "lenient")}, "why": why}


judge_general.cuts_by = {}
judge_general.placeholder = True
