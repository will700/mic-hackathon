"""The judge the overnight run recommends (16 Dec), in the format of shared/app/mask_inbox/docs/writing-a-judge.md.

Design `by_job`: per object and per situation (one mask, three masks, four or more) a small frozen recipe of 1 to 3 label-free
checks (params.json, made by make_judge.py from the overnight design tables). Quality = the chance the mask is not in the
worst quarter, calibrated on our loop masks. Accept cut-offs per mode from conformal risk control counted per milling
sequence or volume (at most 5 / 10 / 20% bad among accepted on our data); reject where 80% of masks were bad.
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
VERSION = PARAMS["version"]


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
        quality = float(np.interp(score, R["iso_x"], R["iso_y"]))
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
        results.append({"rank_score": float(1 / (1 + np.exp(-score))), "quality": min(max(quality, 0.0), 1.0), "pillars": pillars,
                        "map": np.clip(np.nan_to_num(mp), 0, 1).astype(np.float32)})
    best = max(r["quality"] for r in results)
    verdict = {mode: "accept" if best >= R["accept_from"][mode] else "reject" if best <= R["reject_below"] else "review" for mode in ("cautious", "balanced", "lenient")}
    why = (f"{object}, {len(masks)} mask{'s' if len(masks) > 1 else ''}: checks {', '.join(R['checks'])}; best mask's chance of being fine {best:.2f}.")
    return {"masks": results, "verdict": verdict, "why": why}


# The cut-offs depend on the object and the number of masks, so one `cuts` would mislead the page. All of them, for an app that can
# show them: cuts_by[object][situation][mode] = (accept from, reject at or below); situation: "zero" (1-2 masks), "two" (3), "many" (4+).
overnight_judge.cuts_by = {o: {s: {m: (P["accept_from"][m], P["reject_below"]) for m in ("cautious", "balanced", "lenient")}
                               for s, P in v.items() if isinstance(P, dict)} for o, v in PARAMS["objects"].items()}
overnight_judge.placeholder = True  # until the team agrees at 09:00 on 16 Dec (Yoel)
# The app notices changes only in .py and .json files beside this one. After changing ../techniques.py, rerun make_judge.py
# (it rewrites params.json, with a new version), so old results are judged again.
