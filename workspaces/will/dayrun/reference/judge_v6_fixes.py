"""SUPERSEDED 16 Dec 21:24: Yoel folded both changes into judge_v6 itself (commit 113ece8); kept as the tested record of E53.

judge_v6 with the two changes the day run measured on 16 Dec 2026 (evening), as a drop-in function for the judge's owner (Yoel) to take or leave.
judge_v6 itself (workspaces/yoel/judge-audit/judge_v6.py) is imported unchanged.

1. Identical masks are judged once (E47, E40). Identity is tested on the content, not the file: binarised for vesicle and placenta, the class values
   otherwise, with the shape. Copies get the same result as the mask they copy. Why: with 5+ vesicle masks v6 orders by LOO-STAPLE, and one extra copy
   of a bad given mask puts it first in 18% of cases, two copies in 49% (workspaces/will/dayrun/e47/report_e47.md).
2. With 3 to 5 distinct vesicle masks, or exactly 5 placenta masks, order by Fred's rule: the average of each mask's rank by our reference model (v6's own soft
   comparison) and its rank by median overlap with the others (E41: given masks, 5 vesicle masks 0.13 -> 0.59; placenta +0.12 to +0.23;
   own model masks: no clear change; workspaces/will/dayrun/e41/report_e41.md). For 3-4 placenta masks v6 already orders by its reference, which
   does as well or better end to end with the shipped weights (E53), so it is left alone there. Accept is v6's own rule on the new first mask: its median overlap
   with the others >= the object's accept_floor (E46: 0 to 1.3% bad among accepted with either order).
Everything else (maps, reasons, lamella, other objects, 1-2 masks, 6+ masks) is v6's output unchanged.

Use: judge_v6_fixes(image, masks, object="other", spacing=None), the same signature as judge_v6.
Check: uv run --with onnxruntime shared/app/run.py check-judge workspaces/will/dayrun/reference/judge_v6_fixes.py:judge_v6_fixes --object vesicle
"""
import copy
import hashlib
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / "workspaces/yoel/judge-audit"))
import judge_v6 as J  # noqa: E402

SMALL = {"vesicle": (3, 4, 5), "placenta": (5,)}   # placenta 3-4: v6's own reference already wins (E53: 3 masks -0.11 for Fred's rule)


def _key(m, obj):
    a = np.asarray(m)
    v = (a > 0) if obj in ("vesicle", "placenta") else a.astype(np.int64)
    return hashlib.sha1(str(a.shape).encode() + np.packbits(v).tobytes() if v.dtype == bool else str(a.shape).encode() + v.tobytes()).hexdigest()


def _ranks(x):
    """Average ranks, 1 = lowest."""
    x = np.asarray(x, float); o = np.argsort(x, kind="stable"); r = np.empty(len(x)); r[o] = np.arange(1, len(x) + 1)
    for v in np.unique(x):
        t = x == v
        if t.sum() > 1: r[t] = r[t].mean()
    return r


def _fred_order(image, masks, obj, out):
    """Re-order v6's result for 3-5 distinct 3D masks by the average of reference rank and median-overlap rank."""
    if not J.base_models.file(obj): return out
    ms = [J._sanitize_mask(m, 3, binary=True) > 0 for m in masks]
    probs, hard_ref = J._reference_probs(image, obj)
    ref = [J._compare_3d_soft(m, probs, hard_ref, obj)["order"] for m in ms]
    n = len(ms)
    agree = [float(np.median([J._dice(ms[i], ms[j]) for j in range(n) if j != i])) for i in range(n)]
    avg = (_ranks(ref) + _ranks(agree)) / (2.0 * n)   # in (0, 1]; higher = better
    out = copy.copy(out); out["masks"] = [dict(r, rank_score=J._unit(float(a))) for r, a in zip(out["masks"], avg)]
    top = int(np.argmax(avg + 1e-9 * np.arange(n)[::-1]))   # ties: the earlier mask, as argmax would
    floor = J.N["volumes"][obj]["several"]["accept_floor"]; ok = agree[top] >= floor
    out["verdict"] = dict.fromkeys(J.MODES, "accept" if ok else "review")
    out["why"] = (f"With {n} masks, ordered by the average of each mask's rank against our reference model and its rank by overlap with the others. "
                  f"The best mask overlaps the others by {agree[top]:.2f} (median). " + (f"The tool accepts from {floor:.2f}." if ok else f"Below {floor:.2f} the tool asks you."))
    return J._careful(out, obj)


def judge_v6_fixes(image, masks, object="other", spacing=None):
    keys = [_key(m, object) for m in masks]
    first = {}
    for i, k in enumerate(keys): first.setdefault(k, i)
    uniq = sorted(first.values())
    U = [masks[i] for i in uniq]
    out = J.judge_v6(image, U, object, spacing)
    if len(U) in SMALL.get(object, ()):
        out = _fred_order(image, U, object, out)
    if len(U) == len(masks): return out
    pos = {i: p for p, i in enumerate(uniq)}
    res = copy.copy(out); res["masks"] = [copy.copy(out["masks"][pos[first[k]]]) for k in keys]
    res["why"] = out["why"] + f" {len(masks) - len(U)} of the {len(masks)} masks are copies of another and were judged once."
    return res
