"""Judge v5, the judge of the tool until version 6 took its place on 16 Dec. Kept to compare with, and as what later ones build on. It is the work of Will and his Claudes, and of Yoel's and Fred's checks behind it:
workspaces/will/dayrun/reference/judge_with_reference.py (judge_with_reference_accept), on top of workspaces/will/overnight/judge/
overnight_judge.py (version 5). The maths and the limits are theirs, unchanged. Ours are the sentences, written for someone who does not
know our notes. How to bring in a newer version: shared/app/README.md. How good it is: docs/notes/2026-12-16-best-results-by-deliverable.md.

Three or more masks: the masks are compared with each other.
  Lamella: masks whose lamella is in one piece come first (Fred's rule), then by how well each mask fits the image. The score comes from how far the first one agrees with the others.
  Volumes: ordered by agreement. The first one is accepted if it agrees with the others at least as much as the good ones we have seen.
One or two masks: a person decides, as there is too little to compare. With a reference model (models.py), each mask of a volume is
compared with the one our own model draws, and accepted from a limit.
Any other object: general.py. A person decides about every image."""
import json, pathlib
import numpy as np
from .. import models
from . import checks
from .general import any_object

N = json.loads((pathlib.Path(__file__).parent / "numbers.json").read_text(encoding="utf-8"))  # made by shared/app/judge_numbers.py
MODES = ("cautious", "balanced", "lenient")
ONE_PIECE = 0.001  # at most this share of a lamella may lie outside its biggest piece
# Objects that are never accepted. Will's judge_with_reference_accept_safe has vesicles here, as on masks from our own models 21 to 39% of what it
# accepted was bad (workspaces/will/dayrun/e22). Yoel decided on 16 Dec that they keep their Accept: sending every volume to a person is the bottleneck this tool is there to remove
NEVER_ACCEPT = ()
CFG = {"lamella": dict(fg=[2], frag=[1, 2, 3, 4], layer=(1, 2), spacing=(1, 1), down=2, what="lamella"),
       "vesicle": dict(fg=[1], frag=[1], spacing=(2, 1, 1), down=1, what="vesicle"),
       "placenta": dict(fg=[1], frag=[1], spacing=(1, 1, 1), down=2, what="tissue")}


def unit(x):
    return float(min(max(x, 0.0), 1.0))


def dice(a, b):
    s = a.sum() + b.sum()
    return float(2 * (a & b).sum() / s) if s else 1.0


def prepare(image, masks, cfg, flat):
    """The size the checks were measured at: lamella and placenta half as large, vesicles as they are."""
    d, a = cfg["down"], image.astype(np.float32)
    lo, hi = np.percentile(a, [1, 99]); a = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
    if d > 1:
        a = a[tuple(slice(0, (n // d) * d) for n in a.shape)]
        a = a.reshape(sum(([n // d, d] for n in a.shape), [])).mean(tuple(range(1, 2 * a.ndim, 2)))
    cut = lambda m: m[tuple(slice(0, (n // d) * d, d) for n in m.shape)]
    return a, [np.ascontiguousarray(cut(m if flat else m > 0).astype(np.uint8)) for m in masks]


def back(mp, down, shape):
    """A map at the size of the image again. In 2 bytes a pixel, as ten of them for a big volume would fill a laptop otherwise."""
    mp = np.clip(np.nan_to_num(mp), 0, 1).astype(np.float16)
    for ax in range(mp.ndim if down > 1 else 0):
        mp = np.repeat(mp, down, ax)
    full = np.zeros(shape, np.float16); s = tuple(slice(0, min(a, b)) for a, b in zip(full.shape, mp.shape)); full[s] = mp[s]
    return full


def one_mask(rank, quality, map, fit=None, shape=None, others=None):
    said = lambda p: p and {"score": unit(p[0]), "reason": p[1]}
    return {"rank_score": unit(rank), "quality": quality, "map": map, "pillars": {"image_fit": said(fit), "physics": said(shape), "disagreement": said(others)}}


def several_flat(image, masks):
    cfg = CFG["lamella"]; img, ms = prepare(image, masks, cfg, True); n, L, out = len(ms), N["lamella"], []
    agree = [float(np.mean([(m == o).mean() for j, o in enumerate(ms) if j != i])) for i, m in enumerate(ms)]
    order = checks.energy(img, ms).argsort().argsort()
    share = [checks.loose(m, 2) for m in masks]; split = [s > ONE_PIECE for s in share]
    behind = [s and not all(split) for s in split]
    # The image fit cannot learn what a crack looks like where the masks agree on almost none, and a mask with cracks then comes last. So say it (Fred's find)
    cracks = [(m == 3).any() and np.logical_and.reduce([o == 3 for o in ms]).sum() < 20 for m in ms]
    for i, m in enumerate(ms):
        place, quality = (order[i] + 1) / (n + 1), unit(np.interp(agree[i], L["iso_x"], L["iso_y"]))
        out.append(one_mask(place / (n + 1) if behind[i] else place, quality, back(np.mean([o != m for j, o in enumerate(ms) if j != i], 0).astype(np.float32), cfg["down"], image.shape),
                            fit=(place, f"Where the masks differ, {'this one fits the image best' if order[i] == n - 1 else 'another one fits the image better'}."),
                            shape=(1 - min(100 * share[i], 1), (f"The lamella is in pieces: {100 * share[i]:.1f}% of it lies outside its biggest piece." if split[i] else "The lamella is in one piece.")
                                   + (" It marks cracks where the masks agree on almost none, which counts against it." if cracks[i] else "")),
                            others=(agree[i], f"On average, {100 * agree[i]:.1f}% of its pixels are the same as in the other masks.")))
    top = int(np.argmax([r["rank_score"] for r in out])); q = out[top]["quality"]
    return {"masks": out, "verdict": {m: "accept" if q >= L["accept_from"][m] else "reject" if q <= L["reject_below"] + 5e-5 else "review" for m in MODES},
            "why": f"The best mask is the same as the others in {100 * agree[top]:.1f}% of its pixels. Of the masks we tested with that much agreement, {100 * q:.0f} in 100 were good."}


def several_deep(image, masks, object):
    cfg = CFG[object]; img, ms = prepare(image, masks, cfg, False); n, V = len(ms), N["volumes"][object]["several"]
    rest = lambda l, i: [x for j, x in enumerate(l) if j != i]
    on = [m[(slice(None, None, cfg["down"]),) * 3] > 0 for m in masks]
    agree = [float(np.median([dice(m, o) for o in rest(on, i)])) for i, m in enumerate(on)]  # what the limit was measured on
    if object == "placenta":
        ctx = checks.features(img, cfg["spacing"]); fits = [checks.fit_self(m, ctx, stride=2)["value"] for m in ms]; del ctx
        rank = [checks.weighted_vote(m, rest(ms, i), rest(fits, i)) for i, m in enumerate(ms)]
        says = lambda v: f"It overlaps by {v:.2f} with a vote of the other {n - 1} masks, where 1 is a perfect match. Masks that fit the image better count for more in the vote."
    else:
        rank, says = agree, lambda v: f"It overlaps by {v:.2f} with the other {n - 1} masks, where 1 is a perfect match. This is the middle one of the {n - 1} overlaps."
    out = [one_mask(rank[i], unit(np.interp(agree[i], V["x"], V["y"])), back(np.mean([o != m for o in rest(ms, i)], 0).astype(np.float32), cfg["down"], image.shape), others=(rank[i], says(rank[i]))) for i, m in enumerate(ms)]
    top = int(np.argmax([r["rank_score"] for r in out])); ok = agree[top] >= V["accept_floor"]
    return {"masks": out, "verdict": dict.fromkeys(MODES, "accept" if ok else "review"),
            "why": f"The best mask overlaps the others by {agree[top]:.2f}. " + (f"The tool accepts from {V['accept_floor']:.2f}." if ok else f"Below {V['accept_floor']:.2f} the tool asks you.")}


def few(image, masks, object):
    """One or two masks, without a reference model: each is judged alone, by the average of the single checks."""
    cfg, P = CFG[object], N["one_mask"][object]
    img, ms = prepare(image, masks, cfg, object == "lamella"); ctx, out = checks.features(img, cfg["spacing"]), []
    for m in ms:
        z, said, own = [], {}, None
        for t, sign, centre, scale, two_sided in zip(P["checks"], P["sign"], P["centre"], P["scale"], P["two_sided"]):
            r = getattr(checks, t)(m, ctx, stride=2 if m.ndim == 3 else 1, usual=centre, **cfg)
            own = r if t == "fit_self" else own
            v = (r["value"] - centre) / scale
            z.append(float(np.clip((-abs(v) if two_sided else v) * sign, -6, 6)))
            said.setdefault(checks.PILLAR[t], []).append((z[-1], r["reason"]))
        squash = lambda v: float(1 / (1 + np.exp(-np.mean(v))))
        worst = {p: (squash([a for a, _ in l]), min(l)[1]) for p, l in said.items()}
        out.append(one_mask(squash(z), None, back(own["map"] if own["map"] is not None else np.zeros(m.shape, np.float32), cfg["down"], image.shape), fit=worst["image_fit"], shape=worst["physics"]))
    return {"masks": out, "verdict": dict.fromkeys(MODES, "review"), "why": "There is only one mask, so there is nothing to compare it with." if len(ms) == 1 else "There are only two masks. Where they differ, the tool cannot tell which one is right."}


def few_with_model(image, masks, object):
    """One or two masks of a volume, compared with the mask our own model draws."""
    ref, c, out, overlaps = models.reference(image, object), N["volumes"][object], [], []
    for i, m in enumerate(masks):
        r = models.compare(m, ref, object); overlaps.append(r["value"]); d = dice(m > 0, masks[1 - i] > 0) if len(masks) == 2 else None
        out.append(one_mask(r["order"], unit(np.interp(r["value"], c["x"], c["y"])), r["map"], fit=(r["order"], r["reason"]),
                            others=None if d is None else (d, f"It overlaps by {d:.2f} with the other mask, where 1 is a perfect match. That cannot say which of the two is right.")))
    best = max(overlaps); cuts = c["dice_cuts"]
    return {"masks": out, "verdict": {m: "accept" if best >= cuts[m] else "review" for m in MODES},
            "why": f"The {'mask' if len(masks) == 1 else 'better mask'} overlaps by {best:.3f} with the one our own model drew. The tool accepts from " + ", ".join(f"{cuts[m]} ({m})" for m in MODES) + "."}


def careful(out, object):
    if object in NEVER_ACCEPT and "accept" in out["verdict"].values():
        out.update(verdict=dict.fromkeys(MODES, "review"), why=out["why"] + " But for this kind of image that has not proved safe, so the tool asks you.")
    return out


def without_models(image, masks, object, spacing=None):
    """The judge as it is on a computer without the reference models. The sample uses this one, so it looks the same everywhere."""
    if object not in CFG:
        out, why = any_object(image, masks, spacing, one_mask, back)
        return {"masks": out, "verdict": dict.fromkeys(MODES, "review"), "why": why}
    if len(masks) < 3:
        return few(image, masks, object)
    return several_flat(image, masks) if object == "lamella" else careful(several_deep(image, masks, object), object)


def built_in_judge(image, masks, object, spacing=None):
    if len(masks) > 2 or not models.file(object):
        return without_models(image, masks, object, spacing)
    if object != "lamella":
        return careful(few_with_model(image, masks, object), object)
    out, ref = few(image, masks, object), models.reference(image, object)  # lamella: the model says where to look, and not how good the mask is
    for m, r in zip(masks, out["masks"]):
        seen = models.compare(m, ref, object)
        r["map"], r["pillars"]["image_fit"]["reason"] = seen["map"], seen["reason"]
    return out


def cuts(object, masks):
    """The limits on the score, for the page to draw. Only lamella with three or more masks has them: for volumes the limit is on the overlap."""
    L = N["lamella"]
    return {m: (L["accept_from"][m], L["reject_below"]) for m in MODES} if object == "lamella" and masks > 2 else None


for judge in (without_models, built_in_judge):  # the last one is the one the app calls
    judge.placeholder, judge.cuts = False, cuts
