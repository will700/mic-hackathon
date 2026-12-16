"""What the reference models think of an image with one or two masks: _reference_probs and _compare_3d_soft in workspaces/yoel/judge-audit/judge_v6.py.
Unlike v5 it asks how sure the model is of each pixel, and not only what it would draw. The files: ../models.py."""
import numpy as np
import scipy.ndimage as ndi
from ..models import KINDS, THICK, _net, _pad_to, file
from .checks import soft_dice


def reference(image, object):
    """What the model thinks, with the shape of the image: (how likely, the mask it draws). Lamella: how likely each of the five materials
    is, first axis, and class numbers. Otherwise: how likely there is something, and yes or no."""
    run, img = _net(file(object)[0]), np.asarray(image, np.float32); full, flat = img.shape, object == "lamella"
    down = 2 if object != "vesicle" and min(full) >= 2 else 1
    if flat: lo, hi = np.percentile(img, [1, 99]); img = np.clip((img - lo) / (hi - lo + 1e-9), 0, 1)  # in the order of the training: lamella first its greys, then its size
    if down > 1:
        img = img[tuple(slice(0, n // 2 * 2) for n in full)]
        img = img.reshape(sum(([n // 2, 2] for n in img.shape), [])).mean(tuple(range(1, 2 * img.ndim, 2)))
    if flat:
        x, sh = _pad_to(img[None], (16, 16)); p = run(np.ascontiguousarray(x[:, None]).astype(np.float32))[0, :, :sh[0], :sh[1]]
        p = np.exp(p - p.max(0, keepdims=True)); p = (p / (p.sum(0, keepdims=True) + 1e-9)).astype(np.float32)
    else:
        lo, hi = np.percentile(img, [1, 99]); img = np.clip((img - lo) / (hi - lo + 1e-8), 0, 1).astype(np.float16).astype(np.float32); x, sh = _pad_to(img, (16, 16))
        p = np.concatenate([run(np.ascontiguousarray(x[i:i + 8])[:, None])[:, 0, :sh[0], :sh[1]] for i in range(0, len(x), 8)])
        p = (1 / (1 + np.exp(-np.clip(p, -20, 20)))).astype(np.float32)
    for ax in range(p.ndim - len(full), p.ndim if down > 1 else 0): p = p.repeat(2, ax)
    p = np.pad(p, [(0, 0)] * (p.ndim - len(full)) + [(0, f - s) for f, s in zip(full, p.shape[-len(full):])], mode="edge")
    return p, p.argmax(0).astype(np.uint8) if flat else p >= 0.5


def same(mask, drawn, names):
    """Where a mask with several materials differs from the one the model drew, in words."""
    differ, says = mask != drawn, "A model we trained drew its own mask of this image. "
    if not differ.any():
        return says + "The two are the same."
    a, b = divmod(int(np.bincount(np.clip(mask[differ], 0, 4).astype(int) * 5 + drawn[differ], minlength=25).argmax()), 5)
    return f"{says}{100 * (1 - differ.mean()):.1f}% of the pixels are the same. The main difference: {names[a]} here, {names[b]} there."


def compare(mask, likely, drawn, object):
    """How well the mask of one thing matches the model's: value (the overlap, which the limits are about), order to rank by, map, and the
    main kind of difference."""
    m = mask > 0; s = int(m.sum()) + int(drawn.sum()); d = 2 * int((m & drawn).sum()) / s if s else 1.0
    more, less = float((1 - likely[m]).sum()), float(likely[~m].sum())  # marked where the model sees little, and the other way round
    lo, _ = ndi.label(drawn); missed = (lo > 0) & ~np.isin(lo, np.unique(lo[m & (lo > 0)]))
    lm, _ = ndi.label(m); extra = (lm > 0) & ~np.isin(lm, np.unique(lm[drawn & (lm > 0)]))
    kinds = [int(missed.sum()), int(extra.sum()), int((m & ~drawn & ~extra).sum()), int((drawn & ~m & ~missed).sum())]
    return {"value": d, "order": soft_dice(m, likely) - THICK.get(object, 0) * max(0, (more - less) / max(more + less, 1)), "map": np.abs(m.astype(np.float32) - likely).astype(np.float16),
            "reason": f"It overlaps {100 * d:.0f}% with the mask that our own model drew." + (f" The main difference: {KINDS[int(np.argmax(kinds))]}." if any(kinds) else "")}
