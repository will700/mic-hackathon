"""The judge the overnight run recommends (16 Dec), in the format of shared/app/mask_inbox/docs/writing-a-judge.md.

Version 5 (16 Dec, 09:00, after Yoel's checks on the masks we were GIVEN):
- Lamella, 3 or more masks: order by image fit with a short border (energy_l1, the 15 Dec sweep winner: finds the corrected mask in about
  60% of dev images); quality = agreement among the masks, calibrated on the 3 given models of the 132 dev images (params_lamella.json);
  Accept / Reject from conformal cut-offs counted per milling sequence (cross-fitted: balanced accepts 68% with 5.9% bad).
- 3D, 3 or more masks: order by agreement, the best single check on our loop volumes: vesicles plain median Dice with the others,
  placenta overlap with an image-weighted vote. No quality: our calibration did not carry over to the given
  masks, so every verdict is Review.
- Any object, 1 or 2 masks: order by the average of the one-mask checks (params.json); no quality, so Review only (on given masks the
  one-mask average was near the image-only control).
Evidence: docs/notes/2026-12-15-overnight-plan.md (morning brief) and workspaces/will/overnight/.
Works at the resolution the checks were measured at: lamella half size, placenta half size, vesicles as they are.
Try:  maskcheck check-judge workspaces/will/overnight/judge/overnight_judge.py:overnight_judge
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import techniques as T  # noqa: E402  (the overnight technique library, one interface)

PARAMS = json.load(open(os.path.join(HERE, "params.json")))
PL = json.load(open(os.path.join(HERE, "params_lamella.json")))
CFG = {"lamella": dict(fg=[2], frag=[1, 2, 3, 4], layer=(1, 2), spacing=(1, 1), binary=False, down=2),
       "vesicle": dict(fg=[1], frag=[1], spacing=(2, 1, 1), binary=True, down=1),
       "placenta": dict(fg=[1], frag=[1], spacing=(1, 1, 1), binary=True, down=2)}
PILLAR = {k: v[0] for k, v in T.META.items()}
PILLAR["shape_frame"] = "physics"


def _frame(m):  # visual round 3 (vesicles): share of the mask in the outer 10 px frame of each slice, against its share overall
    if m.ndim != 3: return None
    fr = np.zeros(m.shape[1:], bool); fr[:10] = fr[-10:] = True; fr[:, :10] = fr[:, -10:] = True
    v = float((m[:, fr] > 0).mean() / max((m > 0).mean(), 1e-9))
    return {"value": -v, "map": None, "reason": f"the mask is {v:.1f}x as dense in the frame of each slice as overall"}
VERSION = "overnight-5/" + PARAMS["version"] + "/" + PL["version"]


def _energy_l1(img, ms):
    """Image fit with a short border (workspaces/will/sweep-lamella/signals.py energy_l1): a Gaussian per class on local mean (sigma 3, 8)
    and log local contrast, learned where all masks agree; score = log posterior of the mask's labels minus its border length."""
    import scipy.ndimage as ndi
    m3 = ndi.gaussian_filter(img, 3); sd = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 3) - m3 * m3, 0))
    F = np.stack([m3, ndi.gaussian_filter(img, 8), np.log(sd + 1e-3)], -1).reshape(-1, 3)
    F = (F - F.mean(0)) / (F.std(0) + 1e-6)
    L = np.stack([m.ravel() for m in ms], 1).astype(int); agree = (L == L[:, :1]).all(1); rng = np.random.default_rng(0); ll = np.full((len(F), 5), -1e9)
    for k in range(5):
        p = np.flatnonzero(agree & (L[:, 0] == k))
        if len(p) < 20: continue
        Z = F[rng.choice(p, min(4000, len(p)), replace=False)]; mu = Z.mean(0); C = np.atleast_2d(np.cov(Z.T)) + 1e-3 * np.eye(3)
        Ci = np.linalg.inv(C); dd = F - mu; ll[:, k] = -0.5 * (np.einsum("ij,jk,ik->i", dd, Ci, dd) + np.linalg.slogdet(C)[1])
    lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
    bd = lambda lab: ((lab != np.roll(lab, 1, 0)) | (lab != np.roll(lab, 1, 1))).sum()
    return [float(lp[np.arange(len(L)), L[:, a]].sum() - bd(ms[a])) for a in range(len(ms))]


def _up(mp, down, shape):
    if down > 1:
        for ax in range(mp.ndim): mp = np.repeat(mp, down, ax)
    full = np.zeros(shape, np.float32); s_ = tuple(slice(0, min(a, b)) for a, b in zip(full.shape, mp.shape)); full[s_] = mp[s_]
    return np.clip(np.nan_to_num(full), 0, 1).astype(np.float32)


def _review(object, n, why):
    return {m: "review" for m in ("cautious", "balanced", "lenient")}, f"{object}, {n} mask{'s' if n > 1 else ''}: {why}"


def _several(object, masks, ms, img, cfg):
    n = len(ms); dis = [np.mean([o != m for j, o in enumerate(ms) if j != i], 0).astype(np.float32) for i, m in enumerate(ms)]
    if object == "lamella":
        agree = [float(np.mean([(ms[i] == ms[j]).mean() for j in range(n) if j != i])) for i in range(n)]
        e = np.array(_energy_l1(img, ms)); order = e.argsort().argsort()
        res = []
        for i in range(n):
            q = float(np.interp(agree[i], PL["iso_x"], PL["iso_y"]))
            res.append({"rank_score": float((order[i] + 1) / (n + 1)), "quality": min(max(q, 0.0), 1.0),
                        "pillars": {"image_fit": {"score": float((order[i] + 1) / (n + 1)), "reason": f"Fits the image {'best' if order[i] == n - 1 else 'less well'} of the {n} masks (classes learned where all masks agree, short borders preferred)."},
                                    "physics": None,
                                    "disagreement": {"score": agree[i], "reason": f"{100 * agree[i]:.2f}% of its pixels match the other masks."}},
                        "map": _up(dis[i], cfg["down"], np.asarray(masks[i]).shape)})
        top = int(np.argmax([r["rank_score"] for r in res])); qt = res[top]["quality"]
        verdict = {m: "accept" if qt >= PL["accept_from"][m] else "reject" if qt <= PL["reject_below"] else "review" for m in ("cautious", "balanced", "lenient")}
        return {"masks": res, "verdict": verdict, "why": f"lamella, {n} masks: ordered by image fit; the first one's chance of being fine, from agreement, {qt:.2f}."}
    d = lambda a, b: 2 * ((a > 0) & (b > 0)).sum() / ((a > 0).sum() + (b > 0).sum() + 1e-9)
    if object == "placenta":  # the best single check on our placenta loop volumes (0.95): overlap with a vote weighted by each mask's image fit
        ctx = T.features(img, cfg["spacing"]); fits = [T.fit_self(img, m, ctx, stride=2)["value"] for m in ms]
        med = [float(T.agree_fitw(img, ms[i], ctx, others=[ms[j] for j in range(n) if j != i], classes=[1], binary=True,
                                  other_fits=[fits[j] for j in range(n) if j != i])["value"]) for i in range(n)]
    else:  # vesicles: plain median overlap, the best single check on our vesicle loop volumes (0.99)
        med = [float(np.median([d(ms[i], ms[j]) for j in range(n) if j != i])) for i in range(n)]
    res = [{"rank_score": min(max(med[i], 0.0), 1.0), "quality": None,
            "pillars": {"image_fit": None, "physics": None, "disagreement": {"score": min(max(med[i], 0.0), 1.0), "reason": (f"Overlap {med[i]:.2f} with an image-weighted vote of the other {n - 1} masks." if object == "placenta" else f"Median overlap {med[i]:.2f} with the other {n - 1} masks.")}},
            "map": _up(dis[i], cfg["down"], np.asarray(masks[i]).shape)} for i in range(n)]
    verdict, why = _review(object, n, "ordered by agreement; no promise on 3D yet, so a person decides.")
    return {"masks": res, "verdict": verdict, "why": why}


def _prep_image(img, down):
    a = img.astype(np.float32)
    lo, hi = np.percentile(a, [1, 99]); a = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
    if down > 1:
        sl = tuple(slice(0, (n // down) * down) for n in a.shape); a = a[sl]
        sh = sum(([n // down, down] for n in a.shape), []); a = a.reshape(sh).mean(tuple(range(1, 2 * a.ndim, 2)))
    return a


def _prep_mask(m, down, binary):
    m = np.asarray(m)
    if binary: m = (m > 0).astype(np.uint8)
    if down > 1:
        sl = tuple(slice(0, (n // down) * down, down) for n in m.shape); m = m[sl]
    return np.ascontiguousarray(m.astype(np.uint8))


def _situation(n):
    return "zero" if n <= 2 else "two" if n == 3 else "many"   # two masks cannot be told apart by agreement: judge each alone


def _value(t, img, m, ctx, others, cfg, fit=None):
    if t == "shape_frame": return _frame(m)
    kw = dict(fg=cfg["frag"] if t == "shape_frag" else cfg["fg"], spacing=cfg["spacing"], layer=cfg.get("layer"))
    if t in T.OTHERS:
        classes = [1] if cfg["binary"] else [0, 1, 2, 3, 4]
        fits = [fit(o) for o in others] if t == "agree_fitw" else None
        return T.FUN[t](img, m, ctx, others=others, classes=classes, binary=cfg["binary"], other_fits=fits, fg=cfg["fg"])
    return T.FUN[t](img, m, ctx, **kw)


def overnight_judge(image, masks, object, spacing=None):
    cfg = CFG[object]; P = PARAMS["objects"][object]
    situation = _situation(len(masks)); R = P[situation]
    image = np.asarray(image)
    if object == "lamella" and image.ndim == 3: image = image[..., 0]  # RGB-stored greyscale
    img = _prep_image(image, cfg["down"])
    ms = [_prep_mask(m, cfg["down"], cfg["binary"]) for m in masks]
    sh = tuple(min(a, b) for a, b in zip(img.shape, ms[0].shape)); img = img[tuple(slice(0, n) for n in sh)]; ms = [m[tuple(slice(0, n) for n in sh)] for m in ms]
    if len(ms) >= 3:
        return _several(object, masks, ms, img, cfg)
    R = P["zero"]; situation = "zero"
    ctx = T.features(img, cfg["spacing"])
    results, scores = [], []
    cache = {}

    def fit(mm):  # each mask's self-fit once per image (the image-weighted vote needs every other mask's)
        k = next(j for j, x in enumerate(ms) if x is mm)
        if k not in cache: cache[k] = T.fit_self(img, mm, ctx, stride=2 if mm.ndim == 3 else 1)  # 8x faster on volumes, same statistic
        return cache[k]["value"]
    for i, m in enumerate(ms):
        others = [o for j, o in enumerate(ms) if j != i] if situation != "zero" else None
        z, reasons = [], {}
        for t, sg, c, s, two in zip(R["checks"], R["sign"], R["centre"], R["scale"], R["two_sided"]):
            r = (fit(m), cache[i])[1] if t == "fit_self" else _value(t, img, m, ctx, others, cfg, fit)
            v = (r["value"] - c) / s if r is not None else 0.0
            v = -abs(v) if two else v
            zz = float(np.clip(v * sg, -6, 6)); z.append(zz)
            reasons.setdefault(PILLAR[t], []).append((zz, r["reason"] if r is not None else "not measurable"))
        score = float(np.mean(z)); scores.append(score)
        quality = None  # one or two masks: no promise (version 5)
        pillars = {}
        for p in ("image_fit", "physics", "disagreement"):
            if p not in reasons or (p == "disagreement" and situation == "zero"):
                pillars[p] = None; continue
            zz, why = min(reasons[p])
            pillars[p] = {"score": float(1 / (1 + np.exp(-np.mean([a for a, _ in reasons[p]])))), "reason": why[0].upper() + why[1:] + "."}
        # map: where most other masks disagree (three or more masks), else where a classifier learned from this mask disagrees with it
        if situation != "zero":
            mp = np.mean([o != m for o in others], 0).astype(np.float32)
        else:
            fit(m); f = cache[i]; mp = f["map"] if f["map"] is not None else np.zeros(m.shape, np.float32)
        if cfg["down"] > 1:
            for ax in range(mp.ndim): mp = np.repeat(mp, cfg["down"], ax)
            full = np.zeros(np.asarray(masks[i]).shape, np.float32); s_ = tuple(slice(0, min(a, b)) for a, b in zip(full.shape, mp.shape)); full[s_] = mp[s_]; mp = full
        results.append({"rank_score": float(1 / (1 + np.exp(-score))), "quality": quality, "pillars": pillars,
                        "map": np.clip(np.nan_to_num(mp), 0, 1).astype(np.float32)})
    verdict, why = _review(object, len(masks), "one-mask checks order the masks and mark places; no promise with one mask yet, so a person decides.")
    return {"masks": results, "verdict": verdict, "why": why}


# Cut-offs exist only for lamella with 3 or more masks (all other cases go to Review): (accept from, reject at or below) per mode.
overnight_judge.cuts_by = {"lamella": {"three_or_more": {m: (PL["accept_from"][m], PL["reject_below"]) for m in ("cautious", "balanced", "lenient")}}}
overnight_judge.cuts = lambda object, masks: overnight_judge.cuts_by["lamella"]["three_or_more"] if object == "lamella" and masks > 2 else None
overnight_judge.placeholder = True  # until the team agrees at 09:00 on 16 Dec (Yoel)
# The app notices changes only in .py and .json files beside this one. After changing ../techniques.py, rerun make_judge.py
# (it rewrites params.json, with a new version), so old results are judged again.
