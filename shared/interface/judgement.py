# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy"]
# ///
"""Checks that a judge returns what the product needs. The format and the reasons are in
docs/notes/2026-12-15-product-system-design.md, "The interface".

    from judgement import check
    check(judge(image, masks, "lamella"), masks)      # raises ValueError and says what is wrong

Run this file to see it work on a stand-in judge: uv run shared/interface/judgement.py
"""
import numpy as np

PILLARS = ("image_fit", "physics", "disagreement")
MODES = ("cautious", "balanced", "lenient")  # asks a person most often, to least often
VERDICTS = ("accept", "review", "reject")


def check(out, masks):
    def need(ok, message):
        if not ok:
            raise ValueError(message)

    def unit(x, name):
        need(isinstance(x, (int, float, np.number)) and 0 <= x <= 1, f"{name} must be a number from 0 to 1, higher is better. Got {x!r}")

    def text(x, name):
        need(isinstance(x, str) and x.strip(), f"{name} must be a sentence a person can check in the image")

    need(set(out) == {"masks", "verdict", "why"}, f"expected the keys masks, verdict and why. Got {sorted(out)}")
    need(len(out["masks"]) == len(masks), f"{len(masks)} masks went in and {len(out['masks'])} came out")
    for i, (m, mask) in enumerate(zip(out["masks"], masks)):
        need(set(m) == {"rank_score", "quality", "pillars", "map"}, f"mask {i}: expected rank_score, quality, pillars and map. Got {sorted(m)}")
        unit(m["rank_score"], f"mask {i} rank_score")
        if m["quality"] is not None:
            unit(m["quality"], f"mask {i} quality")
        need(set(m["pillars"]) == set(PILLARS), f"mask {i}: pillars must be {PILLARS}. Use None for one that could not run")
        for name, p in m["pillars"].items():
            if p is not None:
                unit(p["score"], f"mask {i} {name} score")
                text(p["reason"], f"mask {i} {name} reason")
        if len(masks) == 1:
            need(m["pillars"]["disagreement"] is None, "with one mask, disagreement must be None")
        if m["map"] is not None:
            need(np.shape(m["map"]) == np.shape(mask), f"mask {i}: the map is {np.shape(m['map'])} and the mask is {np.shape(mask)}")
            need(np.isfinite(m["map"]).all(), f"mask {i}: the map has missing values")
    need(set(out["verdict"]) == set(MODES) and set(out["verdict"].values()) <= set(VERDICTS), f"verdict needs {MODES}, each one of {VERDICTS}")
    best = max(out["masks"], key=lambda m: m["rank_score"])
    if best["quality"] is None:
        need(set(out["verdict"].values()) == {"review"}, "without a quality score the verdict must be review")
    settled = [out["verdict"][m] != "review" for m in MODES]
    need(settled == sorted(settled), "a more cautious mode must never settle a case that a more lenient one sends to a person")
    text(out["why"], "why")
    return out


def stand_in(image, masks, object, spacing=None):
    """The smallest judge that fits. It knows nothing and says so."""
    one = len(masks) == 1
    return {"masks": [{"rank_score": 0.5, "quality": None, "map": np.zeros(m.shape),
                       "pillars": {"image_fit": None, "physics": None,
                                   "disagreement": None if one else {"score": 0.5, "reason": "Stand-in score."}}} for m in masks],
            "verdict": dict.fromkeys(MODES, "review"), "why": "This is a stand-in judge."}


if __name__ == "__main__":
    for shape, n in (((8, 9), 1), ((8, 9), 3), ((4, 8, 9), 8)):
        masks = [np.zeros(shape, np.uint8)] * n
        check(stand_in(np.zeros(shape), masks, "lamella"), masks)
    good = stand_in(None, masks, "lamella")
    for wrong in ({**good, "why": ""}, {**good, "masks": good["masks"][1:]}, {**good, "verdict": dict.fromkeys(MODES, "accept")}):
        try:
            check(wrong, masks)
        except ValueError as e:
            print("caught:", e)
        else:
            raise SystemExit("a wrong result got through")
    print("ok")
