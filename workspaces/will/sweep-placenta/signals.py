# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "scikit-image", "scikit-learn"]
# ///
"""Compute ~30 label-free signals for every mask in every group of every unlocked case.

Groups per case:
  real    : the 10 real candidates (agreement among themselves)
  indep   : 10 synthetic candidates with independent random damage
  paired  : 10 synthetic candidates, 5 recipes x 2 seeds
  pertype : PT (severity 0) + 15 types x 5 severities, each scored against the indep set as 'the others'
Output: OUT/signals/{case}.jsonl, one row per mask, raw signal values (orientation applied in evaluate.py).
No ground truth is read. Candidate ids are the shuffled anonymous c0..c9.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import CACHE, CASES, OUT, load

EDT = ndi.distance_transform_edt
GEOM_FOR_OUTLIER = ["vol", "surf_vol", "flat_face", "curv_std", "sphere_cap", "log_comps", "log_holes",
                    "largest_frac", "skel_end", "skel_branch", "flicker", "mean_depth"]


# ---------------------------------------------------------------- image context
def image_ctx(img):
    g1 = ndi.gaussian_filter(img, 1)
    f = {
        "g0": img, "g1": g1, "g2": ndi.gaussian_filter(img, 2), "g4": ndi.gaussian_filter(img, 4),
        "gm1": ndi.gaussian_gradient_magnitude(img, 1), "gm2": ndi.gaussian_gradient_magnitude(img, 2),
        "log2": ndi.gaussian_laplace(img, 2), "log4": ndi.gaussian_laplace(img, 4),
    }
    for s in (3, 7):
        m = ndi.uniform_filter(img, s)
        f[f"ls{s}"] = np.sqrt(np.maximum(ndi.uniform_filter(img * img, s) - m * m, 0))
    f = {k: v.astype(np.float32) for k, v in f.items()}
    f["gm1_mean"] = float(f["gm1"].mean())
    f["g1_std"] = float(f["g1"].std())
    return f


FEATS = ["g0", "g1", "g2", "g4", "gm1", "gm2", "log2", "log4", "ls3", "ls7"]


def classifier_map(ctx, X_labels, train_mask, rng, n=150_000):
    """HistGradientBoosting on voxel features; returns P(fg) for every voxel."""
    from sklearn.ensemble import HistGradientBoostingClassifier
    idx_pos = np.flatnonzero(train_mask & X_labels)
    idx_neg = np.flatnonzero(train_mask & ~X_labels)
    if len(idx_pos) < 100 or len(idx_neg) < 100:
        return None
    idx = np.concatenate([rng.choice(idx_pos, min(n, len(idx_pos)), replace=False),
                          rng.choice(idx_neg, min(n, len(idx_neg)), replace=False)])
    X = np.stack([ctx[k].ravel()[idx] for k in FEATS], 1)
    y = X_labels.ravel()[idx]
    clf = HistGradientBoostingClassifier(max_iter=150, learning_rate=0.1, max_leaf_nodes=31)
    clf.fit(X, y)
    p = np.empty(X_labels.size, np.float32)
    step = 2_000_000
    for a in range(0, X_labels.size, step):
        Xa = np.stack([ctx[k].ravel()[a:a + step] for k in FEATS], 1)
        p[a:a + step] = clf.predict_proba(Xa)[:, 1]
    return p.reshape(X_labels.shape)


# ---------------------------------------------------------------- STAPLE
def staple(D, iters=30):
    """Binary STAPLE (Warfield 2004) on stack D [k, ...] bool. Returns soft W."""
    # EM over the 2^k distinct vote patterns (weighted by their counts): exact and fast.
    k = len(D)
    code = np.zeros(D.shape[1:], np.int32)
    for j in range(k):
        code |= D[j].astype(np.int32) << j
    cnt = np.bincount(code.ravel(), minlength=2 ** k).astype(np.float64)
    pats = ((np.arange(2 ** k)[:, None] >> np.arange(k)[None, :]) & 1).astype(bool)  # [P, k]
    f = (cnt[:, None] * pats).sum() / (cnt.sum() * k)
    p = np.full(k, 0.9); q = np.full(k, 0.9)
    for _ in range(iters):
        la = np.log(f) + np.where(pats, np.log(p), np.log(1 - p)).sum(1)
        lb = np.log(1 - f) + np.where(pats, np.log(1 - q), np.log(q)).sum(1)
        W = 1 / (1 + np.exp(np.clip(lb - la, -50, 50)))
        cw, cnw = cnt * W, cnt * (1 - W)
        p = np.clip((cw[:, None] * pats).sum(0) / cw.sum(), 1e-4, 1 - 1e-4)
        q = np.clip((cnw[:, None] * ~pats).sum(0) / cnw.sum(), 1e-4, 1 - 1e-4)
    return W.astype(np.float32)[code]


# ---------------------------------------------------------------- per-mask geometry + image fit
def per_mask(m, ctx):
    from skimage.morphology import skeletonize
    r = {}
    nvox = m.sum()
    r["vol"] = float(m.mean())
    if nvox < 50 or nvox > m.size - 50:
        return r
    faces = [np.diff(m.view(np.uint8), axis=a) != 0 for a in range(3)]
    nf = sum(int(f.sum()) for f in faces)
    r["surf_vol"] = nf / nvox
    flat = 0
    for a, F in enumerate(faces):
        size = [5, 5, 5]; size[a] = 1
        op = ndi.maximum_filter(ndi.minimum_filter(F.view(np.uint8), size=size), size=size)
        flat += int((op & F).sum())
    r["flat_face"] = flat / max(nf, 1)
    # curvature of the smoothed mask
    phi = ndi.gaussian_filter(m.astype(np.float32), 1.5)
    gr = np.gradient(phi)
    nrm = np.sqrt(sum(g * g for g in gr)) + 1e-6
    H = sum(np.gradient(g / nrm, axis=i) for i, g in enumerate(gr))
    del gr
    band = np.abs(phi - 0.5) < 0.2
    hb = H[band]
    r["curv_std"] = float(hb.std())
    w = band.astype(np.float32)
    mw = ndi.uniform_filter(w, 5) + 1e-6
    mh = ndi.uniform_filter(H * w, 5) / mw
    vh = ndi.uniform_filter(H * H * w, 5) / mw - mh * mh
    cap = band & (np.sqrt(np.maximum(vh, 0)) < 0.04) & (np.abs(mh) > 0.12) & (np.abs(mh) < 0.4)
    r["sphere_cap"] = float(cap.sum() / max(band.sum(), 1))
    del phi, H, mw, mh, vh, w
    # components / holes
    lab, nc = ndi.label(m)
    sizes = np.bincount(lab.ravel())[1:]
    r["log_comps"] = float(np.log1p(nc))
    r["largest_frac"] = float(sizes.max() / nvox)
    labb, nb = ndi.label(~m)
    border = np.unique(np.concatenate([labb[0].ravel(), labb[-1].ravel(), labb[:, 0].ravel(), labb[:, -1].ravel(),
                                       labb[:, :, 0].ravel(), labb[:, :, -1].ravel()]))
    r["log_holes"] = float(np.log1p(nb - len(border[border > 0])))
    del lab, labb
    # flicker: voxels differing from both neighbours along an axis
    fl = 0
    for a in range(3):
        x = np.moveaxis(m, a, 0)
        fl += int(((x[1:-1] != x[:-2]) & (x[1:-1] != x[2:])).sum())
    r["flicker"] = fl / m.size
    d = EDT(m)
    r["mean_depth"] = float(d[m].mean())
    del d
    # skeleton at 128^3
    m2 = m.reshape(128, 2, 128, 2, 128, 2).mean(axis=(1, 3, 5)) >= 0.5
    sk = skeletonize(m2) > 0
    ns = sk.sum()
    if ns > 0:
        nb26 = ndi.convolve(sk.astype(np.uint8), np.ones((3, 3, 3), np.uint8), mode="constant") - 1
        r["skel_end"] = float(((nb26 == 1) & sk).sum() / ns)
        r["skel_branch"] = float(((nb26 >= 3) & sk).sum() / ns)
    # image fit
    g1 = ctx["g1"]
    a, b = g1[m], g1[~m]
    r["fisher_int"] = float((a.mean() - b.mean()) ** 2 / (a.var() + b.var() + 1e-9))
    tot = g1.var()
    r["otsu_int"] = float(m.mean() * (1 - m.mean()) * (a.mean() - b.mean()) ** 2 / (tot + 1e-12))
    bins = np.linspace(0, 1, 65)
    ha = np.histogram(a, bins)[0] / len(a); hb_ = np.histogram(b, bins)[0] / len(b)
    r["bhatt_int"] = float(-np.log(np.sqrt(ha * hb_).sum() + 1e-9))
    ls = ctx["ls3"]
    a3, b3 = ls[m], ls[~m]
    r["fisher_tex"] = float((a3.mean() - b3.mean()) ** 2 / (a3.var() + b3.var() + 1e-12))
    ls7 = ctx["ls7"]
    a7, b7 = ls7[m], ls7[~m]
    r["otsu_tex"] = float(m.mean() * (1 - m.mean()) * (a7.mean() - b7.mean()) ** 2 / (ls7.var() + 1e-12))
    inner = m & ~ndi.binary_erosion(m)
    outer = ndi.binary_dilation(m) & ~m
    r["edge_grad"] = float(ctx["gm1"][inner].mean() / ctx["gm1_mean"])
    r["edge_step"] = float(abs(g1[inner].mean() - g1[outer].mean()) / ctx["g1_std"])
    return r


def dice(a, b):
    i = np.count_nonzero(a & b)
    return 2 * i / max(np.count_nonzero(a) + np.count_nonzero(b), 1)


def soft_dice(m, p):
    return float(2 * p[m].sum() / (m.sum() + p.sum() + 1e-9))


def agreement(m, others, W_loo):
    r = {}
    k = len(others)
    ds = np.array([dice(m, o) for o in others])
    r["mean_dice"] = float(ds.mean())
    r["mean_dice_excl_nn"] = float(np.sort(ds)[:-1].mean())
    r["median_dice"] = float(np.median(ds))
    vote = np.sum(others, 0, dtype=np.uint8)
    r["dice_loo_majority"] = dice(m, vote > k / 2)
    r["dice_loo_vote3"] = dice(m, vote >= 3)
    r["dice_loo_union"] = dice(m, vote >= 1)
    r["support"] = float(vote[m].mean() / k) if m.any() else 0.0
    maj = vote > k / 2
    r["coverage"] = float((m & maj).sum() / max(maj.sum(), 1))
    sm = m.sum()
    contained_in = sum(1 for o in others if (m & o).sum() >= 0.995 * sm)
    contains = sum(1 for o in others if (m & o).sum() >= 0.995 * o.sum())
    r["containment"] = contains - contained_in
    r["dice_loo_staple"] = dice(m, W_loo > 0.5)
    W = W_loo
    sens = float(W[m].sum() / (W.sum() + 1e-9)); spec = float((1 - W)[~m].sum() / ((1 - W).sum() + 1e-9))
    r["staple_sens_spec"] = (sens + spec) / 2
    return r


def clf_scores(m, p_unan, p_maj, disputed, tag=""):
    r = {}
    if p_unan is not None:
        pd = p_unan[disputed]
        md = m[disputed]
        r["clf_unan_disputed"] = float(np.where(md, pd, 1 - pd).mean()) if disputed.any() else np.nan
        r["clf_unan_softdice"] = soft_dice(m, p_unan)
    if p_maj is not None:
        r["clf_maj_softdice"] = soft_dice(m, p_maj)
        pd = p_maj[disputed]
        r["clf_maj_disputed"] = float(np.where(m[disputed], pd, 1 - pd).mean()) if disputed.any() else np.nan
    return r


def set_context(S, ctx, rng):
    """Everything that depends on a candidate set S [k,...]: vote, classifiers, LOO STAPLE maps."""
    k = len(S)
    vote = S.sum(0, dtype=np.uint8)
    unan = (vote == 0) | (vote == k)
    p_unan = classifier_map(ctx, vote == k, unan, rng)
    p_maj = classifier_map(ctx, vote > k / 2, np.ones_like(unan), rng)
    disputed = ~unan
    return vote, p_unan, p_maj, disputed


def run_group(S, ctx, rng, extra=None):
    """Signals for each member of set S (LOO agreement) and, if extra given, for extra masks vs all of S."""
    k = len(S)
    vote, p_unan, p_maj, disputed = set_context(S, ctx, rng)
    rows = []
    for i in range(k):
        others = np.delete(S, i, 0)
        W = staple(others)
        r = per_mask(S[i], ctx)
        r.update(agreement(S[i], others, W))
        r.update(clf_scores(S[i], p_unan, p_maj, disputed))
        rows.append(r)
    xrows = []
    if extra is not None:
        W = staple(S)
        for m in extra:
            r = per_mask(m, ctx)
            r.update(agreement(m, S, W))
            r.update(clf_scores(m, p_unan, p_maj, disputed))
            xrows.append(r)
    # geometry outlier score: robust z distance from the set's members (LOO for members)
    G = np.array([[r.get(f, np.nan) for f in GEOM_FOR_OUTLIER] for r in rows], float)

    def outl(g, ref):
        med = np.nanmedian(ref, 0)
        mad = np.nanmedian(np.abs(ref - med), 0) * 1.4826 + 1e-6 + 0.01 * np.abs(med)
        return float(np.nanmean(np.clip(np.abs(g - med) / mad, 0, 10)))

    for i, r in enumerate(rows):
        r["geom_outlier"] = outl(G[i], np.delete(G, i, 0))
    for r in xrows:
        r["geom_outlier"] = outl(np.array([r.get(f, np.nan) for f in GEOM_FOR_OUTLIER], float), G)
    return rows, xrows, (p_unan, p_maj)


PARTS = ["indep0", "indep1", "indep2", "indep3", "real", "paired"]


def do_job(job):
    """One resumable unit: (case, part). Parts: real, paired, indep0..3 (indep members + a quarter of pertype)."""
    case, part = job
    out = OUT / "signals" / f"{case}.{part}.jsonl"
    if out.exists():
        return job, "cached"
    img, R = load(case)
    syn = np.load(CACHE / f"{case}_syn.npz")
    unpack = lambda a: np.unpackbits(a, axis=-1)[..., :256].astype(bool)
    meta = json.loads((CACHE / f"{case}_syn.json").read_text())
    ctx = image_ctx(img)
    rng = np.random.default_rng(int(case[2:]) * 10 + PARTS.index(part))
    lines = []
    if part == "real":
        rows, _, _ = run_group(R, ctx, rng)
        for i, r in enumerate(rows):
            lines.append({"case": case, "group": "real", "id": f"c{i}", **r})
    elif part == "paired":
        rows, _, _ = run_group(unpack(syn["paired"]), ctx, rng)
        for i, (r, mm) in enumerate(zip(rows, meta["paired"])):
            lines.append({"case": case, "group": "paired", "id": f"s{i}", "recipe": mm["recipe"], "dice_pt": mm["dice"], **r})
    else:
        k = int(part[-1])
        del R
        pt = unpack(syn["pt"])
        P = unpack(syn["pertype"])
        allx = np.concatenate([pt[None], P]); del P, pt
        xmeta = [{"recipe": [["none", 0.0]], "dice": 1.0}] + meta["pertype"]
        idx = np.array_split(np.arange(len(allx)), 4)[k]
        rows, xrows, _ = run_group(unpack(syn["indep"]), ctx, rng, extra=allx[idx])
        for j, r in zip(idx, xrows):
            mm = xmeta[j]
            lines.append({"case": case, "group": "pertype", "id": f"p{j}", "type": mm["recipe"][0][0],
                          "sev": mm["recipe"][0][1], "dice_pt": mm["dice"], **r})
        if k == 0:
            for i, (r, mm) in enumerate(zip(rows, meta["indep"])):
                lines.append({"case": case, "group": "indep", "id": f"s{i}", "recipe": mm["recipe"], "dice_pt": mm["dice"], **r})
    out.write_text("\n".join(json.dumps(l) for l in lines))
    return job, f"{len(lines)} rows"


if __name__ == "__main__":
    (OUT / "signals").mkdir(parents=True, exist_ok=True)
    cases = sys.argv[1:] or CASES
    jobs = [(c, p) for p in PARTS for c in cases]
    with ProcessPoolExecutor(int(os.environ.get("NPROC", 6))) as ex:
        for job, msg in ex.map(do_job, jobs):
            print(*job, msg, flush=True)
