"""The checks that judge v6 has and v5 has not: workspaces/yoel/judge-audit/judge_v6.py. The maths is theirs, unchanged. Only the sentences are ours,
written for someone who does not know our notes. The others are those of v5, and can be used from here."""
import numpy as np
import scipy.ndimage as ndi
from ..v5.checks import NO_BORDER, ONE_CLASS, PILLAR, _border, features, fit_edge, fit_self, loose, result, shape_area, shape_frag, shape_rough, shape_thick, shape_zjump, shape_frame, cond_dark, fit_fisher, fit_tex  # noqa: F401


def soft_dice(mask, p):
    """The overlap (Dice) of a mask with a chance for each pixel."""
    both = float(mask.sum()) + float(p.sum())
    return float(2 * float(p[mask].sum()) / both) if both > 1e-9 else 1.0


def fit_balanced(mask, ctx, stride=1):
    """fit_self, with every material counted as much as the others. Else small things, such as vesicles, are never found again."""
    if stride > 1 and mask.ndim == 3 and min(mask.shape) >= stride:
        sl = (slice(None, None, stride),) * 3
        r = fit_balanced(mask[sl], {n: ctx[n][sl] for n in ("g1", "g4", "lstd", "grad")})
        for ax in range(3): r["map"] = np.repeat(r["map"], stride, ax)
        r["map"] = r["map"][tuple(slice(0, n) for n in mask.shape)]
        return r
    cl = np.unique(mask)
    if len(cl) < 2: return result(0, ONE_CLASS, np.zeros(mask.shape, np.float32))
    F = np.stack([ctx[n].ravel() for n in ("g1", "g4", "lstd", "grad")], 1).astype(np.float32)
    F = (F - F.mean(0)) / (F.std(0) + 1e-9)
    lab, ll = mask.ravel(), []
    for c in cl:
        idx = np.flatnonzero(lab == c)
        if len(idx) > 20000: idx = idx[::len(idx) // 20000][:20000]
        mu, sd = F[idx].mean(0), F[idx].std(0) + 0.05
        ll.append((0 if len(cl) == 2 else float(np.log((lab == c).mean()))) - 0.5 * (((F - mu) / sd) ** 2).sum(1) - np.log(sd).sum())
    ll = np.stack(ll, 1); p = np.exp(np.clip(ll - ll.max(1, keepdims=True), -30, 0)); p /= p.sum(1, keepdims=True) + 1e-9
    pred, says = cl[p.argmax(1)].reshape(mask.shape), "A simple program learned from this mask what each material looks like. From the image alone "
    if len(cl) == 2:
        m, again = mask > 0, pred > 0
        v = 0.5 * (float((again & m).sum() / max(m.sum(), 1)) + float((~again & ~m).sum() / max((~m).sum(), 1)))
        return result(v, f"{says}it found {100 * v:.0f}% of both again. With luck it would be 50%.", ndi.uniform_filter(np.abs(m.astype(np.float32) - p[:, 1].reshape(mask.shape)), 3))
    wrong = ((ndi.median_filter(pred, size=3) if mask.ndim == 2 else pred) != mask).astype(np.float32); v = float(1 - wrong.mean())
    return result(v, f"{says}it could draw {100 * v:.0f}% of the mask again.", ndi.uniform_filter(wrong, 5))


def _cloud(F, d=1e-3):
    """Where the values of some pixels lie: middle, spread (turned round) and size of the spread, for _near."""
    C = np.atleast_2d(np.cov(F.T)) + d * np.eye(F.shape[1])
    return F.mean(0), np.linalg.inv(C), np.linalg.slogdet(C)[1]


def _near(F, cloud):
    """How well values fit to such a cloud, as a logarithm."""
    d = F - cloud[0]
    return -0.5 * (np.einsum("ij,jk,ik->i", d, cloud[1], d) + cloud[2])


def looks_like(masks, trust, ctx):
    """For each voxel the chance that it is tissue, from the image alone. What tissue looks like is learned where nearly all masks agree."""
    vote = sum(w * (m > 0).astype(np.float32) for w, m in zip(trust, masks)) / max(float(trust.sum()), 1e-9)
    F = np.stack([ctx[k].ravel() for k in ("g1", "g4", "lstd", "grad")], 1).astype(np.float64)
    F = (F - F.mean(0)) / (F.std(0) + 1e-6)
    on, off = ndi.binary_erosion(vote >= 0.75).ravel(), ndi.binary_erosion(vote <= 0.15).ravel()
    if on.sum() < 50: on = (vote >= 0.5).ravel()
    if off.sum() < 50: off = (vote < 0.2).ravel()
    if on.sum() < 20 or off.sum() < 20: return vote
    some = lambda p: p[::max(1, len(p) // 30000)][:30000] if len(p) > 30000 else p
    tissue, empty = (_cloud(F[some(np.flatnonzero(x))], 1e-2) for x in (on, off))
    share = float(np.clip(vote.mean(), 0.05, 0.95))
    return (1 / (1 + np.exp(-np.clip(_near(F, tissue) - _near(F, empty) + np.log(share / (1 - share)), -15, 15)))).reshape(vote.shape).astype(np.float32)


def image_fit(img, ms, rim):
    """How well each mask fits the image where the masks differ, less the length of its borders. What a material looks like is learned
    where all masks agree on it, rim pixels away from every border: in 16-bit images the materials shine into each other there. A crack is thin, so where that leaves too little, most masks must agree.
    Returns (the fit of each mask, for each such pixel the chance of each material, which pixels, whether a mask has cracks of its own)."""
    m3 = ndi.gaussian_filter(img, 3.0); sd = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 3.0) - m3 * m3, 0.0))
    F = np.stack([m3, ndi.gaussian_filter(img, 8.0), np.log(sd + 1e-3)], -1).reshape(-1, 3).astype(np.float64)
    F = (F - F.mean(0)) / (F.std(0) + 1e-6)
    L = np.stack([m.ravel() for m in ms], 1).astype(int); agree = (L == L[:, :1]).all(1); differ = ~agree; most = max(2, int(np.ceil(0.75 * len(ms))))
    cracks = [bool((m == 3).any()) and ((L == 3).sum(1) >= most).sum() < 20 for m in ms]
    if not differ.any():
        return np.zeros(len(ms)), None, differ.reshape(img.shape), cracks
    core = agree & ~ndi.binary_dilation(_border(ms[0]) | differ.reshape(img.shape), iterations=rim).ravel() if rim else agree
    X, lab, ll = F[differ], L[differ], np.full((int(differ.sum()), 5), -1e9)
    for k in range(5):
        for where in (core & (L[:, 0] == k), agree & (L[:, 0] == k), (L == k).sum(1) >= most):
            if where.sum() >= 20:
                ll[:, k] = _near(X, _cloud(F[where]))
                break
    lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
    border = lambda m: int((m[1:] != m[:-1]).sum() + (m[:, 1:] != m[:, :-1]).sum())
    return np.array([float(lp[np.arange(len(lab)), lab[:, a]].sum() - border(m)) for a, m in enumerate(ms)]), np.exp(np.clip(lp, -50, 0)), differ.reshape(img.shape), cracks
