"""A stand-in for the judge. ITS SCORES AND CUT-OFFS ARE INVENTED. Nothing here was tuned, checked or measured, so do not quote them.

It exists so that everything around the judge can be built and tested. It is the fake judge of the mock-up
(workspaces/yoel/mockup/make_results.py), made to take raw images. Replace it with --judge path/to/file.py:function.
"""
import numpy as np
from scipy import ndimage as ndi
from . import OBJECTS

# Accept at or above the first number, reject below the second, otherwise ask a person. A more cautious mode is surer before it
# acts alone, so the gap widens on both sides.
CUTS = {"lenient": (0.84, 0.79), "balanced": (0.90, 0.78), "cautious": (0.96, 0.75)}


def score(x):
    return round(float(np.clip(x, 0, 1)), 2)


def placeholder_judge(image, masks, object, spacing=None):
    names, shape = [c.lower() for c in OBJECTS[object]["classes"]], image.shape
    flat = image.ndim == 2
    if flat:
        image, masks = image[None], [m[None] for m in masks]
    # It looks at every few pixels only, which keeps a 512 cubed volume to seconds and little memory.
    step = [-(-image.shape[0] // 64)] + [max(1, -(-max(image.shape[1:]) // (768 if flat else 256)))] * 2
    pick = tuple(slice(s // 2 if n > s // 2 else 0, None, s) for s, n in zip(step, image.shape))
    im, small = np.asarray(image[pick], np.float32), np.stack([m[pick] for m in masks])
    n = len(small)

    def full(a):  # back to the size of the image
        for axis, s in enumerate(step):
            a = np.repeat(a, s, axis)
        a = a[tuple(slice(0, k) for k in image.shape)]
        return a[0] if flat else a

    if len(names) > 2:
        steep = np.stack([np.hypot(ndi.sobel(s, 0), ndi.sobel(s, 1)) for s in ndi.gaussian_filter(im, (0, 1, 1))])
    votes = np.stack([(small == c).sum(0, dtype=np.uint8) for c in range(len(names))])
    out, asks = [], []
    for i, m in enumerate(small):
        if n == 1:  # nothing to compare with, so it doubts every piece that is apart from the biggest one
            main = 2 if object == "lamella" else 1
            piece, _ = ndi.label(m == main, np.ones((3, 3, 3)))
            sizes = np.bincount(piece.ravel()); sizes[0] = 0
            bad, top = (piece > 0) & (piece != sizes.argmax()) & (object == "lamella"), None
            agree = None
        else:  # where it differs from what most of the others say, without thin differences at a border
            others = votes - (np.arange(len(names))[:, None, None, None] == m)
            top = others.argmax(0).astype(np.uint8)
            bad = ndi.binary_opening((top != m) & (others.max(0) * 2 > n - 1), np.ones((1, 3, 3)))
            if len(names) > 2:
                diff = float(bad.mean())
                agree = {"score": score(1 - diff / 0.035), "reason": f"{100 * diff:.1f}% of the image differs from most of the other masks."}
            else:
                diff = float(bad.sum() / max(1, (m > 0).sum(), (top > 0).sum()))
                agree = {"score": score(1 - diff), "reason": f"{100 * diff:.0f}% of the marked volume differs from most of the other masks."}
        if len(names) > 2:
            extra = max(0, ndi.label(m == 2, np.ones((3, 3, 3)))[1] - 1)
            shape_ = {"score": score(1 / (1 + 0.25 * extra)), "reason": "The lamella is one piece, as expected." if not extra else f"{extra} loose piece{'s' * (extra != 1)}. A lamella should be one slab."}
            edge = np.zeros(m.shape, bool)
            edge[:, :, :-1] |= m[:, :, :-1] != m[:, :, 1:]
            edge[:, :-1] |= m[:, :-1] != m[:, 1:]
            times = float(steep[edge].mean() / max(steep.mean(), 1e-9)) if edge.any() else 0.0
            fit = {"score": score(times / 3.2), "reason": f"The image changes {times:.1f} times more at the mask's border than elsewhere."}
        else:
            lone = int((np.bincount(ndi.label(m, np.ones((3, 3, 3)))[0].ravel())[1:] < 10).sum())
            shape_ = {"score": score(1 / (1 + lone / 40)), "reason": f"{lone} tiny loose piece{'s' * (lone != 1)}."}
            on = m > 0
            gap = float((im[on].mean() - im[~on].mean()) / max(im.std(), 1e-9)) if on.any() and not on.all() else 0.0
            fit = {"score": score(abs(gap) / 1.6), "reason": f"The marked parts are {'darker' if gap < 0 else 'brighter'} than the rest, by {abs(gap):.1f} times the image's usual spread of greys."}
        parts = [(agree, .5), (shape_, .25), (fit, .25)]
        q = sum(p["score"] * w for p, w in parts if p) / sum(w for p, w in parts if p)
        # Across cases only the lamella numbers are claimed to mean the same, and only with something to compare with.
        out.append({"rank_score": round(q, 4), "quality": score(q) if agree and object == "lamella" else None,
                    "pillars": {"image_fit": fit, "physics": shape_, "disagreement": agree}, "map": full(bad)})
        pairs = np.bincount(m[bad].astype(int) * len(names) + top[bad]) if top is not None and bad.any() else None
        asks.append(sorted(divmod(int(pairs.argmax()), len(names)), key=lambda k: (k == 0, k)) if pairs is not None else None)
    best = max(range(n), key=lambda i: out[i]["rank_score"])
    q = out[best]["quality"]
    verdict = dict.fromkeys(CUTS, "review") if q is None else {k: "accept" if q >= a else "reject" if q < r else "review" for k, (a, r) in CUTS.items()}
    if n == 1:
        why = "There is only one mask, and some parts of it look loose." if out[0]["map"].any() else "There is only one mask, so there is nothing to compare it with."
    elif q is not None and q < CUTS["balanced"][1]:
        why = f"None of the {n} masks scores well."
    elif asks[best]:  # asks, and does not say which mask claims what, so the person looks first
        a, b = (names[k] for k in asks[best])
        why = f"The masks disagree. Is it {a} or {b}?" if len(names) > 2 else f"The masks disagree. Is it {'a vesicle' if a == 'vesicle' else a} or not?"
    else:
        why = "Nothing stands out."
    return {"masks": out, "verdict": verdict, "why": why}


placeholder_judge.placeholder = True
placeholder_judge.cuts = CUTS
