"""The overnight technique library, one interface for all three datasets (2D lamella label maps, 3D binary masks).

Every technique: f(image, mask, others=None, spacing=None, ctx=None) -> dict(value, map, reason)
  value: higher = better mask, except TWO_SIDED ones (raw measurement; the judge turns it into "distance from normal"
         using training-fold values only). map: per-pixel suspicion (higher = worse) or None.
It never sees a file name, a slot, a dataset name or the truth. ctx holds things computed once per image (features).
"""
import numpy as np
import scipy.ndimage as ndi

# technique -> (pillar, by_need group, needs_image, needs_others, two_sided, kind of mistake it points at, sentence)
META = {
    "fit_fisher": ("image_fit", "mask_image", 1, 0, 0, "class", "How much of the image brightness the mask's classes explain (more = the regions differ in brightness as they should)."),
    "fit_tex": ("image_fit", "mask_image", 1, 0, 0, "class", "How much of the local texture (roughness, edges) the mask's classes explain."),
    "fit_edge": ("image_fit", "mask_image", 1, 0, 0, "thick", "Whether the mask's borders sit on real edges in the image (edge strength on the border, relative to the image)."),
    "fit_self": ("image_fit", "mask_image", 1, 0, 0, "class", "A simple pixel classifier learned from this mask alone: how much of the mask it can reproduce from the image."),
    "cond_dark": ("image_fit", "mask_image", 1, 0, 0, "missing", "Share of the mask's borders that run through very dark parts of the image, where masks tend to drop structure."),
    "shape_frag": ("physics", "mask", 0, 0, 0, "split", "How many small loose pieces the mask has, for its size (fewer = better)."),
    "shape_rough": ("physics", "mask", 0, 0, 1, "thick", "Border length for the mask's size, compared with what is normal for this kind of object."),
    "shape_area": ("physics", "mask", 0, 0, 1, "missing", "Share of the image the object covers, compared with what is normal."),
    "shape_thick": ("physics", "mask", 0, 0, 1, "thick", "Typical thickness of the object, compared with what is normal."),
    "shape_zjump": ("physics", "mask", 0, 0, 0, "split", "3D only: how much the mask jumps between slices, compared with within a slice (slice-by-slice models jump)."),
    "shape_layer": ("physics", "mask", 0, 0, 0, "missing", "Object rule: a protective layer (lamella: Pt) should run across the full width of the object it caps. Share of the width it covers."),
    "agree_median": ("disagreement", "others", 0, 1, 0, "extra", "Median overlap with the other masks."),
    "agree_vote": ("disagreement", "others", 0, 1, 0, "extra", "Overlap with the vote of the other masks (a third or more for 3D, the commonest label for lamella)."),
    "agree_fitw": ("disagreement", "others", 1, 1, 0, "extra", "Overlap with a vote of the other masks in which each counts by how well it fits the image."),
    "agree_size": ("disagreement", "others", 0, 1, 1, "extra", "Object size against the vote of the other masks: bigger means extra or too thick, smaller means missing or too thin."),
    "agree_ds": ("disagreement", "others", 0, 1, 0, "extra", "Dawid-Skene style: this mask's reliability estimated from the agreement table of all masks."),
}
TWO_SIDED = {k for k, v in META.items() if v[4]}


def features(img, spacing):
    s = np.asarray(spacing, float); s = s / s.min()
    sg = lambda x, k: ndi.gaussian_filter(x, k / s)
    g1, g4 = sg(img, 1.0), sg(img, 4.0)
    grad = ndi.gaussian_gradient_magnitude(img, 1.5 / s)
    m3, q3 = sg(img, 3.0), sg(img * img, 3.0)
    lstd = np.sqrt(np.clip(q3 - m3 * m3, 0, None))
    return dict(g1=g1, g4=g4, grad=grad, lstd=lstd, dark=g4 < np.percentile(g4, 15))


def _r2(x, lab, classes):
    tot = x.var() * x.size + 1e-12
    within = sum(x[lab == c].var() * (lab == c).sum() for c in classes if (lab == c).sum() > 1)
    return 1 - within / tot


def _classes(mask):
    return [c for c in np.unique(mask)]


def _border(mask):
    b = np.zeros(mask.shape, bool)
    for ax in range(mask.ndim):
        d = np.diff(mask, axis=ax) != 0
        sl0 = [slice(None)] * mask.ndim; sl1 = [slice(None)] * mask.ndim
        sl0[ax] = slice(0, -1); sl1[ax] = slice(1, None)
        b[tuple(sl0)] |= d; b[tuple(sl1)] |= d
    return b


def fit_fisher(image, mask, ctx, **k):
    cl = _classes(mask)
    if len(cl) < 2: return dict(value=0.0, map=None, reason="the mask has one class only")
    v = _r2(ctx["g1"], mask, cl)
    return dict(value=float(v), map=None, reason=f"the mask's classes explain {100 * v:.0f}% of the brightness")


def fit_tex(image, mask, ctx, **k):
    cl = _classes(mask)
    if len(cl) < 2: return dict(value=0.0, map=None, reason="the mask has one class only")
    v = 0.5 * (_r2(ctx["lstd"], mask, cl) + _r2(ctx["grad"], mask, cl))
    return dict(value=float(v), map=None, reason=f"the mask's classes explain {100 * v:.0f}% of the texture")


def fit_edge(image, mask, ctx, **k):
    b = ctx.get("_b") if ctx.get("_bm") is mask else _border(mask)
    if b.sum() == 0: return dict(value=0.0, map=None, reason="no borders")
    g = ctx["grad"]; ref = np.percentile(g, 90) + 1e-9
    v = float(g[b].mean() / ref)
    mp = np.where(b, 1 - np.clip(g / ref, 0, 1), 0).astype(np.float32)
    return dict(value=v, map=mp, reason=f"borders sit on edges {v:.2f} as strong as the image's strong edges")


def fit_self(image, mask, ctx, rng=None, stride=1, **k):
    """stride > 1 (3D, used by the app's judge for speed): the same statistic estimated on every stride-th voxel per axis."""
    if stride > 1 and mask.ndim == 3:
        sl = (slice(None, None, stride),) * 3
        sub = {n: ctx[n][sl] for n in ("g1", "g4", "lstd", "grad")}
        r = fit_self(image, mask[sl], sub, rng=rng)
        if r["map"] is not None:
            mp = r["map"]
            for ax in range(3): mp = np.repeat(mp, stride, ax)
            r["map"] = mp[tuple(slice(0, n) for n in mask.shape)]
        return r
    cl = _classes(mask)
    if len(cl) < 2: return dict(value=0.0, map=None, reason="the mask has one class only")
    F = np.stack([ctx[n].ravel() for n in ("g1", "g4", "lstd", "grad")], 1)
    F = (F - F.mean(0)) / (F.std(0) + 1e-9)
    lab = mask.ravel()
    rng = rng or np.random.default_rng(0)
    ll = []
    for c in cl:
        idx = np.flatnonzero(lab == c)
        if len(idx) > 20000: idx = rng.choice(idx, 20000, replace=False)
        mu, sd = F[idx].mean(0), F[idx].std(0) + 0.05
        pri = np.log((lab == c).mean())
        ll.append(pri - 0.5 * (((F - mu) / sd) ** 2).sum(1) - np.log(sd).sum())
    ll = np.stack(ll, 1)
    pred = np.asarray(cl)[ll.argmax(1)].reshape(mask.shape)
    pred = ndi.median_filter(pred, size=3) if mask.ndim == 2 else pred
    wrong = pred != mask
    v = 1 - wrong.mean() if len(cl) > 2 else 2 * ((pred > 0) & (mask > 0)).sum() / ((pred > 0).sum() + (mask > 0).sum() + 1e-9)
    return dict(value=float(v), map=ndi.uniform_filter(wrong.astype(np.float32), 5), reason=f"a classifier learned from this mask reproduces {100 * v:.0f}% of it")


def cond_dark(image, mask, ctx, **k):
    b = _border(mask)
    if b.sum() == 0: return dict(value=0.0, map=None, reason="no borders")
    d = ctx["dark"]
    v = float((b & d).sum() / b.sum())
    near = ndi.binary_dilation(b, iterations=3)
    return dict(value=-v, map=(d & near).astype(np.float32), reason=f"{100 * v:.0f}% of the borders run through very dark image")


def _fg(mask, fg):
    return np.isin(mask, fg) if fg is not None else mask > 0


def shape_frag(image, mask, ctx, fg=None, **k):
    n_small, small = 0, np.zeros(mask.shape, bool)
    for c in (fg if fg is not None else [1]):
        lab, n = ndi.label(mask == c)
        if n <= 1: continue
        sz = np.bincount(lab.ravel())[1:]
        keep = sz >= max(sz.max() * 0.01, 1)
        tiny = ~keep
        n_small += int(tiny.sum()); small |= np.isin(lab, np.flatnonzero(tiny) + 1)
    area = max(_fg(mask, fg).sum(), 1)
    v = -np.log1p(n_small / (area / 1e4))
    return dict(value=float(v), map=small.astype(np.float32), reason=f"{n_small} small loose pieces")


def shape_rough(image, mask, ctx, fg=None, **k):
    f = _fg(mask, fg); a = f.sum()
    if a == 0: return dict(value=0.0, map=None, reason="empty mask")
    b = _border(f).sum() / 2
    v = b / a ** ((mask.ndim - 1) / mask.ndim)
    return dict(value=float(v), map=None, reason=f"border length {v:.1f} for the size")


def shape_area(image, mask, ctx, fg=None, **k):
    v = float(_fg(mask, fg).mean())
    return dict(value=v, map=None, reason=f"covers {100 * v:.1f}% of the image")


def shape_thick(image, mask, ctx, fg=None, spacing=None, **k):
    from skimage.morphology import skeletonize
    f = _fg(mask, fg)
    if f.sum() == 0: return dict(value=0.0, map=None, reason="empty mask")
    sl = [f] if f.ndim == 2 else [f[z] for z in range(0, f.shape[0], max(1, f.shape[0] // 12))]
    vals = []
    for s in sl:
        if s.sum() < 10: continue
        d = ndi.distance_transform_edt(s)
        sk = skeletonize(s)
        if sk.any(): vals.append(2 * d[sk])
    if not vals: return dict(value=0.0, map=None, reason="too small to measure")
    v = float(np.median(np.concatenate(vals)))
    return dict(value=v, map=None, reason=f"typical thickness {v:.1f} pixels")


def shape_zjump(image, mask, ctx, fg=None, **k):
    if mask.ndim != 3: return None
    f = _fg(mask, fg)
    dz = (f[1:] != f[:-1]).sum() / (f[1:] | f[:-1]).sum().clip(1)
    dx = (f[:, :, 1:] != f[:, :, :-1]).sum() / (f[:, :, 1:] | f[:, :, :-1]).sum().clip(1)
    v = dz / (dx + 1e-9)
    mp = np.zeros(f.shape, np.float32); mp[1:] += (f[1:] != f[:-1])
    return dict(value=-float(v), map=mp, reason=f"changes {v:.1f}x more between slices than within one")


def shape_layer(image, mask, ctx, layer=None, **k):
    if layer is None: return None
    lay, obj = layer
    cols = np.flatnonzero((mask == obj).sum(0) > 3)
    if not len(cols): return dict(value=0.0, map=None, reason="no object found")
    cov = (mask[:, cols[0]:cols[-1] + 1] == lay).any(0)
    v = float(cov.mean())
    mp = np.zeros(mask.shape, np.float32); mp[:, cols[0]:cols[-1] + 1][:, ~cov] = (mask[:, cols[0]:cols[-1] + 1][:, ~cov] == obj)
    return dict(value=v, map=mp, reason=f"the layer covers {100 * v:.0f}% of the object's width")


def dice_multi(a, b, classes):
    ds = []
    for c in classes:
        x, y = a == c, b == c
        s = x.sum() + y.sum()
        if s: ds.append(2 * (x & y).sum() / s)
    return float(np.mean(ds)) if ds else 1.0


def _vote(others, binary, weights=None):
    w = np.ones(len(others)) if weights is None else np.asarray(weights, float)
    if binary:
        acc = sum(wi * (o > 0) for wi, o in zip(w, others)) / w.sum()
        return (acc >= 1 / 3).astype(np.uint8), acc
    cl = np.unique(np.concatenate([np.unique(o) for o in others]))
    cnt = np.stack([sum(wi * (o == c) for wi, o in zip(w, others)) for c in cl])
    return cl[cnt.argmax(0)].astype(np.uint8), cnt.max(0) / w.sum()


def agree_median(image, mask, ctx, others, classes, **k):
    d = [dice_multi(mask, o, classes) for o in others]
    dis = np.mean([o != mask for o in others], 0).astype(np.float32)
    v = float(np.median(d))
    return dict(value=v, map=dis, reason=f"median overlap {v:.2f} with {len(others)} other masks")


def agree_vote(image, mask, ctx, others, classes, binary, **k):
    v_, _ = _vote(others, binary)
    v = dice_multi(mask, v_, classes)
    return dict(value=v, map=(v_ != mask).astype(np.float32), reason=f"overlap {v:.2f} with the vote of the others")


def agree_fitw(image, mask, ctx, others, classes, binary, other_fits=None, **k):
    w = np.clip(np.asarray(other_fits, float), 1e-3, None) ** 4 if other_fits is not None else None
    v_, _ = _vote(others, binary, w)
    v = dice_multi(mask, v_, classes)
    return dict(value=v, map=(v_ != mask).astype(np.float32), reason=f"overlap {v:.2f} with the image-weighted vote of the others")


def agree_ds(image, mask, ctx, others, classes, binary, **k):
    allm = [mask] + list(others)
    w = np.ones(len(allm))
    for _ in range(5):
        if binary:
            cons = ((sum(wi * (m > 0) for wi, m in zip(w, allm)) / w.sum()) >= 0.5).astype(np.uint8)
        else:
            cons, _ = _vote(allm, False, w)
        acc = np.clip([dice_multi(m if not binary else (m > 0).astype(np.uint8), cons, classes) for m in allm], 0.01, 0.999)
        w = np.log(acc / (1 - acc)).clip(0.01)
    return dict(value=float(acc[0]), map=None, reason=f"estimated reliability {acc[0]:.2f} from the agreement table")


def agree_size(image, mask, ctx, others, classes, binary, fg=None, **k):
    v_, _ = _vote(others, binary)
    a, b = _fg(mask, fg).sum(), _fg(v_, fg).sum()
    v = float((a - b) / max(b, 1))
    return dict(value=v, map=None, reason=f"the object is {100 * abs(v):.0f}% {'bigger' if v > 0 else 'smaller'} than in the vote of the others")


ONE = ["fit_fisher", "fit_tex", "fit_edge", "fit_self", "cond_dark", "shape_frag", "shape_rough", "shape_area", "shape_thick", "shape_zjump", "shape_layer"]
OTHERS = ["agree_median", "agree_vote", "agree_fitw", "agree_ds", "agree_size"]
FUN = {n: globals()[n] for n in ONE + OTHERS}
