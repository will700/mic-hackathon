"""A proposal, not the team's judge: the judge the app ships (judge_with_reference_accept), except that lamella with three or more masks is ordered by a
small network trained to find the human-corrected mask (learned_pick.py, input 'set': the image, the mask, and what the other masks say), after Fred's
one-piece rule. Everything else (3D, one or two masks, quality, verdict limits, maps, the physics and disagreement reasons) is unchanged.

    maskcheck check-judge workspaces/will/judge100/judge_learned.py:judge_with_learned_pick --object lamella

Why (workspaces/will/judge100/README.md): on the 132 dev images, in folds of whole milling sequences, the network puts the corrected mask first far more
often than image fit does. What it is NOT: a quality number. Its score finds the corrected mask; among model masks only it was not tested as an order
(see the README), so the verdict still comes from agreement, exactly as before.
Needs onnxruntime and the weights from train_final.py in data/_work/judge100/weights/ (or the folder PICK_WEIGHTS names). Without them it returns the shipped judge.
"""
import glob, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../dayrun/reference")))
import numpy as np  # noqa: E402
import judge_with_reference as JR  # noqa: E402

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


def judge_with_learned_pick(image, masks, object, spacing=None):
    out = JR.judge_with_reference_accept(image, masks, object, spacing)
    if object != "lamella" or len(masks) < 3 or not _sessions(): return out
    import scipy.ndimage as ndi
    n = len(masks); sc = learned_scores(image, masks)
    def piece(m):
        sz = np.bincount(ndi.label(_plane(m) == 2)[0].ravel())[1:]; return float(1 - sz.max() / sz.sum()) if len(sz) else 1.0
    br = np.array([piece(m) > JR.PIECE_LIMIT for m in masks]); br = br & ~br.all()
    order = np.argsort(np.argsort(sc - 1e9 * br))   # 0 = last; masks whose lamella is in pieces go after the others
    for r, o in zip(out["masks"], order):
        r["rank_score"] = float((o + 1) / (n + 1)); place = n - int(o)
        r["pillars"]["image_fit"] = {"score": float((o + 1) / (n + 1)), "reason": f"A network trained on corrected masks of other lamellae puts this mask {place} of {n} "
                                     "(it sees the image, this mask and where the others differ). This is an order, not a quality number."}
    top = int(np.argmax(order)); qt = out["masks"][top]["quality"]; PL = JR.O.PL
    out["verdict"] = {m: "accept" if qt >= PL["accept_from"][m] else "reject" if qt <= PL["reject_below"] + 5e-5 else "review" for m in ("cautious", "balanced", "lenient")}
    out["why"] = (f"lamella, {n} masks: one-piece masks first, then by a network trained to find the corrected mask; "
                  f"the first one's chance of being fine, from agreement, {qt:.2f}.")
    return out


judge_with_learned_pick.cuts_by = JR.judge_with_reference.cuts_by
judge_with_learned_pick.placeholder = True   # a proposal until Will and the team say yes
