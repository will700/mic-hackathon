"""A proposal, not the team's judge: judge v6 (workspaces/yoel/judge-audit/judge_v6.py, unchanged), except that for lamella with three or more masks
FIRST PLACE is chosen by a small network trained to find the human-corrected mask (learned_pick.py, input 'set': the image, the mask, and what the other
masks say), after the same one-piece rule. The order of the other masks, every quality number, the verdict limits, the maps and the physics and
disagreement reasons are v6's. 3D, and one or two masks: exactly v6.

    uv run --project shared/app --with onnxruntime maskcheck check-judge workspaces/will/judge100/judge_learned.py:judge_with_learned_pick --object lamella

Why (workspaces/will/judge100/README.md): on the 132 dev images, in folds of whole milling sequences, the network puts the corrected mask first far more
often than image fit does. What it is NOT: a quality number. Its score finds the corrected mask; it does not say how many pixels a mask has wrong, so the
verdict still comes from agreement, with v6's limits, for the mask now first.
Needs onnxruntime and the weights from train_final.py in data/_work/judge100/weights/ (or the folder PICK_WEIGHTS names). Without them it returns v6.
"""
import glob, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../yoel/judge-audit")))
import numpy as np  # noqa: E402
import judge_v6 as V6  # noqa: E402

WEIGHTS = os.environ.get("PICK_WEIGHTS", os.path.abspath(os.path.join(HERE, "../../../data/_work/judge100/weights")))
_SESS = None


def _sessions():
    global _SESS
    if _SESS is None:
        import onnxruntime as ort
        _SESS = [ort.InferenceSession(f, providers=[p for p in ("CUDAExecutionProvider", "CPUExecutionProvider") if p in ort.get_available_providers()])
                 for f in sorted(glob.glob(os.path.join(WEIGHTS, "pick_set_s*.onnx")))]
    return _SESS


def _plane(a):
    a = np.asarray(a)
    return a[..., 0] if a.ndim == 3 and a.shape[-1] in (3, 4) else (a[0] if a.ndim == 3 else a)


def learned_scores(image, masks):
    """One number per mask, higher = more likely the corrected one. Same inputs as learned_pick.py 'set': one-hot mask, image scaled between its 1st and
    99th percentile, share of the other masks giving each class; the network's output is averaged over a band around the mask's borders and the disputed places."""
    import scipy.ndimage as ndi
    im = _plane(image).astype(np.float32); lo, hi = np.percentile(im, [1, 99]); im = np.clip((im - lo) / max(hi - lo, 1e-6), 0, 1).astype(np.float32)
    ms = np.stack([_plane(m) for m in masks]).astype(np.int64); n, H, W = ms.shape
    ph, pw = (-H) % 8, (-W) % 8
    if ph or pw: im = np.pad(im, ((0, ph), (0, pw)), mode="edge"); ms = np.pad(ms, ((0, 0), (0, ph), (0, pw)), mode="edge")
    oh = (ms[:, None] == np.arange(5)[None, :, None, None]).astype(np.float32)
    b = np.zeros(ms.shape, bool); b[:, :-1] |= ms[:, :-1] != ms[:, 1:]; b[:, :, :-1] |= ms[:, :, :-1] != ms[:, :, 1:]
    dis = (ms != ms[:1]).any(0)
    w = np.maximum(ndi.maximum_filter(b.astype(np.float32), size=(1, 17, 17), mode="constant"), ndi.maximum_filter(dis.astype(np.float32), size=17, mode="constant")[None])
    x = np.concatenate([oh, np.broadcast_to(im[None, None], (n, 1) + im.shape), (oh.sum(0, keepdims=True) - oh) / (n - 1)], 1).astype(np.float32)
    w8 = w.reshape(n, w.shape[1] // 8, 8, w.shape[2] // 8, 8).mean((2, 4)); tot = 0.0
    for s in _sessions():
        for fl in (False, True):
            y = np.concatenate([s.run(None, {"x": np.ascontiguousarray(x[k:k + 1, :, :, ::-1] if fl else x[k:k + 1])})[0] for k in range(n)])[:, 0]
            ww = w8[:, :, ::-1] if fl else w8; tot = tot + (y * ww).reshape(n, -1).sum(1) / np.maximum(ww.reshape(n, -1).sum(1), 1e-6)
    return tot / (2 * len(_sessions()))


def judge_with_learned_pick(image, masks, object="other", spacing=None):
    out = V6.judge_v6(image, masks, object, spacing)
    if object != "lamella" or len(masks) < 3 or not _sessions(): return out
    n = len(masks); sc = learned_scores(image, masks)
    split = [V6.checks.loose(_plane(m), 2) > V6.ONE_PIECE for m in masks]; behind = np.array([s and not all(split) for s in split])   # v6's one-piece rule
    old = np.array([r["rank_score"] for r in out["masks"]]); top = int(np.argmax(sc - 1e9 * behind)); was = int(np.argmax(old))
    place = n - np.argsort(np.argsort(sc))
    for i, r in enumerate(out["masks"]):
        fit = r["pillars"].get("image_fit") or {"score": float(old[i])}
        fit["reason"] = (f"A network trained on corrected masks of other lamellae puts this mask {int(place[i])} of {n} (it sees the image, this mask and where the "
                         "others differ). That is an order, not a quality number.")
        r["pillars"]["image_fit"] = fit
    if top == was: return out
    rest = sorted((i for i in range(n) if i != top), key=lambda i: old[i])   # v6's order for the other masks
    out["masks"][top]["rank_score"] = 1.0
    for pos, i in enumerate(rest): out["masks"][i]["rank_score"] = float((pos + 1) / (n + 1))
    q = out["masks"][top]["quality"]; L = V6.N["lamella"]
    out["verdict"] = {m: ("accept" if q >= L["accept_from"][m] else "reject" if q <= L["reject_below"] + 5e-5 else "review") for m in V6.MODES}
    out["why"] = (f"First place by a network trained to find the corrected mask (v6's image fit chose another); the other masks in v6's order. "
                  f"Of tested masks that agree with the others as much as the first one does, {100 * q:.0f} in 100 were good.")
    return V6._careful(out, object)


judge_with_learned_pick.cuts_by = getattr(V6.judge_v6, "cuts_by", None)
judge_with_learned_pick.cuts = V6.cuts
judge_with_learned_pick.placeholder = True   # a proposal until Will and the team say yes
