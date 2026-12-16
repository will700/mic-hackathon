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


def _reference_only(image, masks, object, with_dice=False):
    """3D with one or two masks, without running v5's one-mask checks (they no longer order anything here): about 3 s a vesicle volume instead of 25."""
    ctx, results, dice = {}, [], []
    for i, m in enumerate(masks):
        r = ref_agree(image, m, ctx, object=object); sc = float(min(max(r["order_value"], 0.0), 1.0)); dice.append(float(r["value"]))
        dis = None
        if len(masks) == 2:
            d = _dice(m, masks[1 - i]); dis = {"score": d, "reason": f"Overlap {d:.2f} with the other mask (two masks cannot say which is right; the reference decides the order)."}
        results.append({"rank_score": sc, "quality": None, "map": r["map"],
                        "pillars": {"image_fit": {"score": sc, "reason": "Compared with our trained reference model (a model of what this object looks like in such images). " + r["reason"]},
                                    "physics": None, "disagreement": dis}})
    verdict, _ = O._review(object, len(masks), "")
    out = {"masks": results, "verdict": verdict, "why": "Ordered by overlap with our trained reference model, which needs no other mask; no promise yet, so a person decides."}
    return (out, dice) if with_dice else out


def judge_with_reference(image, masks, object, spacing=None):
    if object in ("vesicle", "placenta") and len(masks) <= 2:
        return _reference_only(image, masks, object)
    out = O.overnight_judge(image, masks, object, spacing)
    if len(masks) >= 3:
        return _one_piece_first(masks, out) if object == "lamella" else out
    ctx = {}
    if object == "lamella":   # keep v5's order (loose pieces etc.), but mark places from the reference: 80% of wrong pixels in 10% of the image (E6c)
        for m, res in zip(masks, out["masks"]):
            r = ref_agree(image, m, ctx, object="lamella"); res["map"] = r["map"]
            res["pillars"]["image_fit"] = {"score": float(res["pillars"]["image_fit"]["score"]) if res["pillars"].get("image_fit") else float(r["value"]),
                                           "reason": r["reason"]}
        return out
    return out


PIECE_LIMIT = 0.001   # Fred's rule: at most 0.1% of the lamella outside its biggest piece


def _one_piece_first(masks, out):
    """Lamella, 3+ masks (Fred's rule, day run E24): masks whose lamella (class 2) is not in one piece (more than 0.1% outside the biggest piece) go
    after those that are, unless all break it; v5's image-fit order holds inside each group. The verdict is then taken for the new first mask with v5's
    limits. E24, 132 dev images, 4 given masks: corrected mask first 66% per image (energy_l1 alone 60%), per sequence 55.5% against 50.0%
    (+5.6 points, +0.4 to +12.7), no image made worse at any of 20 seeds."""
    import scipy.ndimage as ndi
    share = []
    for m in masks:
        lam = np.asarray(m) == 2
        if lam.ndim == 3: lam = lam[..., 0] if lam.shape[-1] in (3, 4) else lam[0]
        sz = np.bincount(ndi.label(lam)[0].ravel())[1:]; share.append(float(1 - sz.max() / sz.sum()) if len(sz) else 1.0)
    br = np.array(share) > PIECE_LIMIT; n = len(masks)
    # Reason only (order and verdict unchanged): v5's image fit has no crack model when the masks agree on fewer than 20 crack pixels (half size), so any
    # crack pixel then costs a huge penalty and that mask goes last: a hidden "no stray cracks" rule (Fred, 16 Dec, docs/notes/2026-12-16-fred-lamella-failures.md).
    hs = [np.asarray(m) for m in masks]; hs = [(m[..., 0] if m.ndim == 3 and m.shape[-1] in (3, 4) else (m[0] if m.ndim == 3 else m))[::2, ::2] for m in hs]
    agreed_cracks = int(np.logical_and.reduce([m == 3 for m in hs]).sum()); stray = [int((m == 3).sum()) if agreed_cracks < 20 else 0 for m in hs]
    for r, b, sh, st in zip(out["masks"], br, share, stray):
        why = f"The lamella is in pieces: {100 * sh:.1f}% of it lies outside its biggest piece." if b else "The lamella is in one piece."
        if st: why += f" It marks cracks ({st} pixels at half size) where the masks agree on almost none, so image fit puts it behind masks without them."
        r["pillars"]["physics"] = {"score": float(1 - min(sh * 100, 1.0)), "reason": why}
    moved = br.any() and not br.all()
    if moved:
        for r, b in zip(out["masks"], br):
            if b: r["rank_score"] = float(r["rank_score"] / (n + 1))   # below every mask that keeps the rule (those are at least 1 / (n + 1))
    top = int(np.argmax([r["rank_score"] for r in out["masks"]])); qt = out["masks"][top]["quality"]; PL = O.PL
    # reject_below was rounded to 4 places (0.0357) below its own step (0.035714), so that step was never rejected (Yoel's app agent, 16 Dec). Intended: reject it.
    # On the 396 given model masks the step holds 28 masks, 96% bad; the reject set becomes 33 masks, 97% bad (was 5). Accept limits unchanged (their calibration used the same comparison).
    out["verdict"] = {m: "accept" if qt >= PL["accept_from"][m] else "reject" if qt <= PL["reject_below"] + 5e-5 else "review" for m in ("cautious", "balanced", "lenient")}
    if moved:
        out["why"] = (f"lamella, {n} masks: masks whose lamella is in one piece first ({int(br.sum())} not), then by image fit; "
                      f"the first one's chance of being fine, from agreement, {qt:.2f}.")
    return out


judge_with_reference.cuts_by = O.overnight_judge.cuts_by
judge_with_reference.cuts = O.overnight_judge.cuts
judge_with_reference.placeholder = True   # a proposal until the team agrees


# ---- opt-in: Accept with one or two 3D masks (day run E12). Not the default: the team decides promises.
import json  # noqa: E402
import numpy as np  # noqa: E402
_CAL = json.load(open(os.path.join(HERE, "calibration_loop.json")))   # e17/recalibrate.py: model trained on loop volumes, cut-offs set on the sealed volumes it never saw


def judge_with_reference_accept(image, masks, object, spacing=None):
    """judge_with_reference, plus for vesicles and placenta with one or two masks: quality = calibrated chance the mask is not in the worst quarter of
    given masks (isotonic on the reference's Dice), and Accept when the best mask's Dice with the reference reaches the mode's cut-off. Uses the reference trained on
    loop volumes only, with cut-offs set on the sealed volumes it never saw (E17; cross-fitted E12 with half models: cautious accepts 43% of vesicle / 50% of
    placenta masks with 5 to 6% bad; truth = vote). Three or more masks: Accept the top (v5's order) when its agreement reaches the floor (E19). Never Reject."""
    if object not in ("vesicle", "placenta"):
        return judge_with_reference(image, masks, object, spacing)
    if len(masks) >= 3:
        return _accept_several(image, masks, object, spacing)
    out, dice = _reference_only(image, masks, object + "@loop", with_dice=True)   # the model the cut-offs were set for
    c = _CAL[object]; best = max(dice)   # cut-offs and quality were set on the plain Dice; the order uses the E25 thickness penalty
    for r, d in zip(out["masks"], dice):
        r["quality"] = float(np.clip(np.interp(d, c["x"], c["y"]), 0, 1))
    out["verdict"] = {m: ("accept" if best >= c["dice_cuts"][m] else "review") for m in ("cautious", "balanced", "lenient")}
    out["why"] = (f"Ordered by overlap with our trained reference model, which needs no other mask; accepted from an overlap of {c['dice_cuts']['cautious']} "
                  f"(cautious), {c['dice_cuts']['balanced']} (balanced), {c['dice_cuts']['lenient']} (lenient), else a person decides.")
    return out


def _accept_several(image, masks, object, spacing):
    """3D, three or more masks (E19): v5's order unchanged; quality = isotonic chance from each mask's median Dice with the others (placenta at half size, as measured);
    Accept when the top mask's agreement is at least the lowest top agreement seen on the given masks (vesicles 0.748, placenta 0.792), else Review. Never Reject.
    Evidence: the agreement top was never in the worst quarter with all given masks (0 of 58 volumes by vote; 7 of 7 good on real labels)."""
    out = O.overnight_judge(image, masks, object, spacing); c = _CAL[object]["several"]
    ms = [np.asarray(m) > 0 for m in masks]
    if object == "placenta": ms = [m[::2, ::2, ::2] for m in ms]
    ag = [float(np.median([_dice(a, b) for j, b in enumerate(ms) if j != i])) for i, a in enumerate(ms)]
    for r, g in zip(out["masks"], ag): r["quality"] = float(np.clip(np.interp(g, c["x"], c["y"]), 0, 1))
    top = int(np.argmax([r["rank_score"] for r in out["masks"]])); ok = ag[top] >= c["accept_floor"]
    out["verdict"] = {m: ("accept" if ok else "review") for m in ("cautious", "balanced", "lenient")}
    out["why"] = (f"{len(masks)} masks: ordered as judge v5; the first one agrees with the others at {ag[top]:.2f}, "
                  + ("at least the lowest seen for a good first mask, so accepted." if ok else f"below the lowest seen for a good first mask ({c['accept_floor']}), so a person decides."))
    return out


judge_with_reference_accept.cuts_by = judge_with_reference.cuts_by
judge_with_reference_accept.cuts = judge_with_reference.cuts
judge_with_reference_accept.placeholder = True


# ---- proposal after E22 (16 Dec, 14:23): the same judge with the vesicle Accept switched off.
def judge_with_reference_accept_safe(image, masks, object, spacing=None):
    """judge_with_reference_accept, except vesicles never get Accept (always Review; order, quality, maps and reasons unchanged).
    Why (E22): on masks from our own 11 trained vesicle models (real model mistakes), the shipped vesicle Accept breaks its promise: one or two masks,
    balanced accepts 87% with 33% bad (target 10%; fair line after the audit); three or more, 72% with 16% bad. A cut that restores it on model masks (reference 0.89, agreement 0.83,
    chosen in volume folds) accepts none of the given masks: model masks agree with the reference and with each other far more than given masks do, so
    no single cut serves both. Placenta holds (E22). Lamella does not hold either on model masks (E23: rarely accepts, but 45% of what it accepts is below the strict line; E35), yet it is left unchanged here: this function only switches vesicles off."""
    out = judge_with_reference_accept(image, masks, object, spacing)
    if object == "vesicle" and any(v == "accept" for v in out["verdict"].values()):
        out["verdict"] = {m: ("review" if v == "accept" else v) for m, v in out["verdict"].items()}
        out["why"] += " Vesicles: no promise yet (masks from real models fool these limits), so a person decides."
    return out


judge_with_reference_accept_safe.cuts_by = judge_with_reference.cuts_by
judge_with_reference_accept_safe.cuts = judge_with_reference.cuts
judge_with_reference_accept_safe.placeholder = True


# ---- proposal after E34: for a lab's own lamella models, order 3+ masks by agreement (after the one-piece rule), not image fit.
def judge_with_reference_accept_agree(image, masks, object, spacing=None):
    """judge_with_reference_accept, except lamella with 3+ masks: one-piece masks first, then by agreement (mean share of pixels matching the others).
    Why (E34, 132 dev images, half size, pixels lost by the first mask against the best): our 8 models' masks 0.40% (image fit 2.09%, random 2.58%); 3 random
    of them 0.44% (1.16%); the 3 given model masks 0.06% (0.13%). Image fit stays better at finding a human-corrected mask among model masks (the organisers'
    lamella test: 66% against 33% for agreement), so use this when the pool holds model outputs only. Verdict: the same calibrated agreement limits, for the new first mask."""
    out = judge_with_reference_accept(image, masks, object, spacing)
    if object != "lamella" or len(masks) < 3: return out
    import scipy.ndimage as ndi
    ms = [np.asarray(m) for m in masks]; ms = [m[..., 0] if m.ndim == 3 and m.shape[-1] in (3, 4) else (m[0] if m.ndim == 3 else m) for m in ms]
    ms = [m[::2, ::2] for m in ms]; n = len(ms)
    ag = [float(np.mean([(ms[i] == ms[j]).mean() for j in range(n) if j != i])) for i in range(n)]
    def piece(m):
        sz = np.bincount(ndi.label(m == 2)[0].ravel())[1:]; return float(1 - sz.max() / sz.sum()) if len(sz) else 1.0
    br = np.array([piece(m) > PIECE_LIMIT for m in ms]); br = br & ~br.all()
    order = np.argsort(np.argsort([a - (1.0 if b else 0.0) for a, b in zip(ag, br)]))
    for r, o in zip(out["masks"], order): r["rank_score"] = float((o + 1) / (n + 1))
    top = int(np.argmax([r["rank_score"] for r in out["masks"]])); qt = out["masks"][top]["quality"]; PL = O.PL
    out["verdict"] = {m: "accept" if qt >= PL["accept_from"][m] else "reject" if qt <= PL["reject_below"] + 5e-5 else "review" for m in ("cautious", "balanced", "lenient")}
    out["why"] = f"lamella, {n} masks: one-piece masks first, then by agreement with the others; the first one's chance of being fine, from agreement, {qt:.2f}."
    return out


judge_with_reference_accept_agree.cuts_by = judge_with_reference.cuts_by
judge_with_reference_accept_agree.cuts = judge_with_reference.cuts
judge_with_reference_accept_agree.placeholder = True


# ---- proposal after E36 (and Fred's fewer-masks test): with 3 to 5 3D masks, order by each mask's own score (the reference), not agreement.
SMALL_MAX = 5


def judge_with_reference_accept_small(image, masks, object, spacing=None):
    """judge_with_reference_accept, except vesicles and placenta with 3 to 5 masks: ordered by each mask's overlap with the reference model (as with
    1 or 2 masks), and the Accept check (E19 floor on agreement) is made for that first mask. Why (E36, 58 loop and sealed volumes, truth = vote of the given masks
    left out): with 3 masks the reference orders at 0.55 vesicles / 0.61 placenta against agreement 0.38 / 0.46; with 5, first is best 40% / 49% against
    22% / 30%. Fred found the same on the 7 labelled volumes. With 6 or more masks agreement is kept (all 8 vesicle masks: agreement 0.88 against 0.73)."""
    if object not in ("vesicle", "placenta") or not 3 <= len(masks) <= SMALL_MAX:
        return judge_with_reference_accept(image, masks, object, spacing)
    out = judge_with_reference_accept(image, masks, object, spacing)
    ref, _ = _reference_only(image, masks, object + "@loop", with_dice=True)   # the reference the Accept limits were set for (expert review: not in-sample on sealed volumes)
    c = _CAL[object]["several"]; ms = [np.asarray(m) > 0 for m in masks]
    if object == "placenta": ms = [m[::2, ::2, ::2] for m in ms]
    ag = [float(np.median([_dice(a, b) for j, b in enumerate(ms) if j != i])) for i, a in enumerate(ms)]
    for r, rr in zip(out["masks"], ref["masks"]):
        r["rank_score"] = rr["rank_score"]; r["pillars"]["image_fit"] = rr["pillars"]["image_fit"]
    top = int(np.argmax([r["rank_score"] for r in out["masks"]])); ok = ag[top] >= c["accept_floor"]
    out["verdict"] = {m: ("accept" if ok else "review") for m in ("cautious", "balanced", "lenient")}
    out["why"] = (f"{len(masks)} masks: ordered by overlap with our trained reference model (better than agreement with few masks); the first one agrees with the others at {ag[top]:.2f}, "
                  + ("at least the lowest seen for a good first mask, so accepted." if ok else f"below the lowest seen for a good first mask ({c['accept_floor']}), so a person decides."))
    return out


judge_with_reference_accept_small.cuts_by = judge_with_reference.cuts_by
judge_with_reference_accept_small.cuts = judge_with_reference.cuts
judge_with_reference_accept_small.placeholder = True


# ---- bug-fix proposal (16 Dec expert review, docs/notes/2026-12-16-expert-review.md): fixes verified v5/accept bugs without changing judge_with_reference_accept in place.
def judge_with_reference_accept_fixed(image, masks, object, spacing=None):
    """judge_with_reference_accept with verified bug fixes:
    1. 2-mask 3D Accept checks dice[top] (the #1-ranked mask) rather than max(dice) across both masks.
    2. 16-bit lamella images route safely to Review (E21: energy_l1 is 26%/seq on 16-bit).
    3. Safely handles 3-channel RGB-stored greyscale 2D images and ensures float32 maps.
    Note: keeps the rounded lamella accept_from limits unchanged (E38 proved full precision would admit unchecked steps with 29-65% bad).
    """
    arr = np.asarray(image)
    is_u16 = arr.dtype == np.uint16
    if object == "lamella" and arr.ndim == 3 and arr.shape[-1] in (3, 4):
        arr = arr[..., 0]
    if object in ("vesicle", "placenta") and len(masks) <= 2:
        out, dice = _reference_only(arr, masks, object + "@loop", with_dice=True)
        c = _CAL[object]
        for r, d in zip(out["masks"], dice):
            r["quality"] = float(np.clip(np.interp(d, c["x"], c["y"]), 0, 1))
        top = int(np.argmax([r["rank_score"] for r in out["masks"]]))
        top_dice = dice[top]
        out["verdict"] = {m: ("accept" if top_dice >= c["dice_cuts"][m] else "review") for m in ("cautious", "balanced", "lenient")}
        out["why"] = (f"Ordered by overlap with our trained reference model; the {'mask' if len(masks) == 1 else 'top-ranked mask'} overlaps by {top_dice:.3f}, "
                      f"accepted from {c['dice_cuts']['cautious']} (cautious), {c['dice_cuts']['balanced']} (balanced), {c['dice_cuts']['lenient']} (lenient), else a person decides.")
        return out
    out = judge_with_reference_accept(arr, masks, object, spacing)
    if object == "lamella" and len(masks) >= 3 and is_u16:
        out["verdict"] = {m: "review" for m in ("cautious", "balanced", "lenient")}
        out["why"] += " 16-bit lamella image: image fit is unreliable here (E21), so a person decides."
    for r in out["masks"]:
        if r["map"] is not None and np.asarray(r["map"]).dtype == bool:
            r["map"] = np.asarray(r["map"], dtype=np.float32)
    return out


judge_with_reference_accept_fixed.cuts_by = judge_with_reference.cuts_by
judge_with_reference_accept_fixed.cuts = judge_with_reference.cuts
judge_with_reference_accept_fixed.placeholder = True
