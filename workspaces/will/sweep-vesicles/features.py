"""Label-free quality signals for one vesicle-membrane mask. Every signal is oriented a priori so that
HIGHER = BETTER (orientation fixed before seeing any benchmark result; see SIGNALS for the rationale).

Families: agreement (uses the other candidates), shape (mask only, sometimes vs the case's typical values from
all candidates), image (tomogram only), z (slice-to-slice consistency).
"""
import numpy as np
import scipy.ndimage as ndi
from skimage.measure import euler_number

S26 = np.ones((3, 3, 3), bool)
S6 = ndi.generate_binary_structure(3, 1)
X2D = np.zeros((3, 3, 3), bool)
X2D[1] = ndi.generate_binary_structure(2, 1)
Q2D = np.zeros((3, 3, 3), bool)
Q2D[1] = True  # 8-connected in-plane

SIGNALS = {
    # name: (family, rationale)
    "agree_mean_dice": ("agreement", "mean Dice with the other candidates"),
    "agree_median_dice": ("agreement", "median Dice with the other candidates (robust to near-copies)"),
    "agree_max_dice": ("agreement", "Dice with the most similar other candidate"),
    "agree_soft_dice_vote": ("agreement", "Dice with the soft vote map of the other candidates"),
    "agree_vote_precision": ("agreement", "mean vote fraction of the others under the mask (favours removers)"),
    "agree_vote_recall": ("agreement", "share of the others' half-vote covered by the mask (favours adders)"),
    "agree_bounds": ("agreement", "-(voxels outside the superset intersection + subset-union voxels missed)/|M|"),
    "shape_ncomp_dev": ("shape", "-|log(#components / case median #components)|"),
    "shape_speck_frac": ("shape", "-share of voxels in components < 20 voxels"),
    "shape_ring_closure": ("shape", "share of 2D ring pieces (area>=15) that enclose a hole"),
    "shape_euler_shell": ("shape", "share of 3D components (>=100 vox) with Euler number 2 (closed shell)"),
    "shape_lumen_frac": ("shape", "share of components (>=100 vox) with a lumen in their middle slice"),
    "shape_radius_spread": ("shape", "-size-weighted mean of std(r)/mean(r) about each component's centroid"),
    "shape_sphericity": ("shape", "size-weighted mean sqrt(min/max PCA eigenvalue), z scaled x2"),
    "shape_size_cv": ("shape", "-CV of component diameters (>=100 vox)"),
    "shape_size_outlier": ("shape", "-share of mask in components with diameter outside 0.5-2x the case median"),
    "shape_thickness_dev": ("shape", "-|mean in-plane half-thickness - case median| / case median"),
    "shape_thickness_cv": ("shape", "-CV of in-plane thickness at ridge voxels"),
    "img_dark": ("image", "-mean locally-normalised intensity under the mask (membranes are dark)"),
    "img_contrast_band": ("image", "(mean band - mean mask)/pooled std; band = 2-px in-plane ring around mask"),
    "img_auc_band": ("image", "AUC of darkness separating mask voxels from the band"),
    "img_lumen_contrast": ("image", "mean lumen intensity - mean mask intensity"),
    "img_sheet_mean": ("image", "mean Hessian dark-sheet response under the mask"),
    "img_sheet_dice": ("image", "Dice with thresholded dark-sheet map, near candidates"),
    "img_sheet_recall": ("image", "share of the strong dark-sheet voxels near the mask (1 px) that the mask covers"),
    "img_edge": ("image", "mean in-plane gradient magnitude on the mask's outer boundary"),
    "img_logreg_ll": ("image", "in-sample log-likelihood of a 3-feature logistic image model of the mask, near candidates"),
    "z_slice_dice": ("z", "area-weighted Dice between consecutive slices"),
    "z_area_smooth": ("z", "-mean |area change| between consecutive slices / area"),
    "z_end_taper": ("z", "-share of components (>=100 vox) whose first/last slice area exceeds 40% of max (cut caps)"),
}


def dice(a, b):
    s = a.sum() + b.sum()
    return 2 * np.logical_and(a, b).sum() / s if s else 1.0


def case_context(I_n, S, cands):
    """Per-case quantities shared by all masks: image maps, vote, typical shape values over the 8 candidates."""
    vote = np.sum(cands, 0).astype(np.int8)
    union = vote > 0
    near = ndi.binary_dilation(union, X2D, iterations=4)
    Sf = S.astype(np.float32)
    In = I_n.astype(np.float32)
    med_vol = np.median([c.sum() for c in cands])
    s_near = Sf[near]
    thr = np.sort(s_near)[-int(min(med_vol, len(s_near) - 1))]
    sheet_T = (Sf >= thr) & near
    gy = ndi.sobel(In, 1)
    gx = ndi.sobel(In, 2)
    grad = np.hypot(gy, gx)
    # image features for the logistic model
    In3 = ndi.gaussian_filter(In, (1, 2, 2))
    ctx = dict(In=In, S=Sf, vote=vote, near=near, sheet_T=sheet_T, grad=grad, In3=In3)
    # structure-based bounds
    from pseudo import structure
    st = structure(cands)
    ctx["struct"] = st
    ctx["L"] = np.any([cands[j] for j in st["subs"]], 0) if st["subs"] else np.zeros_like(cands[0])
    ctx["U"] = cands[st["sup"][0]] & cands[st["sup"][1]]
    # typical values over the candidates (reference for 'deviation' signals)
    ref = [shape_basics(c) for c in cands]
    ctx["ref_ncomp"] = np.median([r["n"] for r in ref])
    ctx["ref_diam"] = np.median(np.concatenate([r["diam"] for r in ref]))
    ctx["ref_halft"] = np.median([r["halft"] for r in ref])
    return ctx


def shape_basics(M):
    lab, n = ndi.label(M, S26)
    sizes = np.bincount(lab.ravel(), minlength=n + 1)
    objs = ndi.find_objects(lab)
    diam, spread, spher, w, eul, lum, taper = [], [], [], [], [], [], []
    for i, sl in enumerate(objs, 1):
        if sl is None or sizes[i] < 100:
            continue
        comp = lab[sl] == i
        p = np.argwhere(comp).astype(np.float32)
        p[:, 0] *= 2
        c = p.mean(0)
        r = np.linalg.norm(p - c, axis=1)
        diam.append(2 * r.mean())
        spread.append(r.std() / (r.mean() + 1e-6))
        ev = np.linalg.eigvalsh(np.cov((p - c).T) + 1e-6 * np.eye(3))
        spher.append(np.sqrt(max(ev[0], 0) / ev[2]))
        w.append(sizes[i])
        eul.append(euler_number(np.pad(comp, 1), connectivity=3) == 2)
        areas = comp.sum((1, 2))
        zmid = int(np.argmax(areas))
        filled = ndi.binary_fill_holes(comp[zmid])
        lum.append(filled.sum() > comp[zmid].sum())
        taper.append(max(areas[0], areas[-1]) > 0.4 * areas.max() and len(areas) > 1)
    edt = ndi.distance_transform_edt(M, sampling=[1e3, 1, 1]) if M.any() else np.zeros(M.shape)
    halft = float(edt[M].mean()) if M.any() else 0.0
    return dict(lab=lab, n=n, sizes=sizes, diam=np.array(diam), spread=np.array(spread), spher=np.array(spher),
                w=np.array(w, float), eul=np.array(eul), lum=np.array(lum), taper=np.array(taper), halft=halft,
                edt=edt)


def features(M, ctx, others):
    """M: bool mask. others: list of the OTHER candidate masks (for the real candidates, the 7 others; for
    synthetic masks, all 8 real candidates)."""
    f = {}
    vol = M.sum()
    In, S = ctx["In"], ctx["S"]
    # ---------------- agreement
    d = np.array([dice(M, o) for o in others])
    f["agree_mean_dice"] = d.mean()
    f["agree_median_dice"] = np.median(d)
    f["agree_max_dice"] = d.max()
    v = np.sum(others, 0).astype(np.float32) / len(others)
    f["agree_soft_dice_vote"] = 2 * v[M].sum() / (vol + v.sum())
    f["agree_vote_precision"] = v[M].mean()
    half = v >= 0.5
    f["agree_vote_recall"] = (M & half).sum() / max(half.sum(), 1)
    f["agree_bounds"] = -((M & ~ctx["U"]).sum() + (ctx["L"] & ~M).sum()) / max(vol, 1)
    # ---------------- shape
    b = shape_basics(M)
    f["shape_ncomp_dev"] = -abs(np.log(max(b["n"], 1) / ctx["ref_ncomp"]))
    small = np.where(b["sizes"] < 20)[0]
    small = small[small > 0]
    f["shape_speck_frac"] = -b["sizes"][small].sum() / max(vol, 1)
    # 2D ring closure
    filled = ndi.binary_fill_holes(M, X2D)
    flab, fn = ndi.label(filled, Q2D)
    farea = np.bincount(flab.ravel(), minlength=fn + 1)
    holes = np.bincount(flab[filled & ~M], minlength=fn + 1)
    big = farea >= 15
    big[0] = False
    f["shape_ring_closure"] = (holes[big] > 0).mean() if big.any() else 0.0
    w = b["w"]
    if len(w):
        f["shape_euler_shell"] = b["eul"].mean()
        f["shape_lumen_frac"] = b["lum"].mean()
        f["shape_radius_spread"] = -np.average(b["spread"], weights=w)
        f["shape_sphericity"] = np.average(b["spher"], weights=w)
        f["shape_size_cv"] = -b["diam"].std() / (b["diam"].mean() + 1e-6)
        out = (b["diam"] < 0.5 * ctx["ref_diam"]) | (b["diam"] > 2 * ctx["ref_diam"])
        f["shape_size_outlier"] = -w[out].sum() / max(vol, 1)
        f["z_end_taper"] = -b["taper"].mean()
    else:
        for k in ("shape_euler_shell", "shape_lumen_frac", "shape_radius_spread", "shape_sphericity",
                  "shape_size_cv", "shape_size_outlier", "z_end_taper"):
            f[k] = np.nan
    f["shape_thickness_dev"] = -abs(b["halft"] - ctx["ref_halft"]) / ctx["ref_halft"]
    edt = b["edt"]
    ridge = M & (edt >= ndi.maximum_filter(edt, footprint=Q2D))
    t = edt[ridge]
    f["shape_thickness_cv"] = -t.std() / (t.mean() + 1e-6) if len(t) else np.nan
    # ---------------- image
    band = ndi.binary_dilation(M, X2D, iterations=2) & ~M
    im, ib = In[M], In[band]
    f["img_dark"] = -im.mean()
    f["img_contrast_band"] = (ib.mean() - im.mean()) / np.sqrt(0.5 * (im.var() + ib.var()) + 1e-6)
    f["img_auc_band"] = _auc(-im, -ib)
    lumen = filled & ~M
    f["img_lumen_contrast"] = (In[lumen].mean() - im.mean()) if lumen.any() else np.nan
    f["img_sheet_mean"] = S[M].mean()
    f["img_sheet_dice"] = dice(M, ctx["sheet_T"])
    nearM = ndi.binary_dilation(M, S6) & ctx["sheet_T"]
    f["img_sheet_recall"] = (M & nearM).sum() / max(nearM.sum(), 1)
    outer = ndi.binary_dilation(M, X2D) & ~M
    f["img_edge"] = ctx["grad"][outer].mean()
    f["img_logreg_ll"] = _logreg_ll(M, ctx)
    # ---------------- z consistency
    a = M[:-1] & M[1:]
    area = M.sum((1, 2)).astype(float)
    f["z_slice_dice"] = 2 * a.sum() / max(area[:-1].sum() + area[1:].sum(), 1)
    nzs = area > 0
    da = np.abs(np.diff(area))
    f["z_area_smooth"] = -(da.sum() / max(area[nzs].sum(), 1))
    return f


def _auc(pos, neg, n=50_000, seed=0):
    rng = np.random.default_rng(seed)
    if len(pos) == 0 or len(neg) == 0:
        return np.nan
    pos = pos[rng.integers(0, len(pos), min(n, len(pos)))]
    neg = neg[rng.integers(0, len(neg), min(n, len(neg)))]
    allv = np.concatenate([pos, neg])
    ranks = np.empty(len(allv))
    ranks[np.argsort(allv, kind="mergesort")] = np.arange(1, len(allv) + 1)
    return (ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def _logreg_ll(M, ctx):
    """Fit p(M | intensity, smoothed intensity, sheetness) on voxels near the candidates; return mean log-lik
    relative to the base rate (so a mask that is no easier to explain than its own volume scores ~0)."""
    # region: near the candidates OR near this mask (so additions far from the candidates are scored too)
    region = ctx["near"] | ndi.binary_dilation(M, X2D, iterations=4)
    nz = np.flatnonzero(region)
    idx = nz[np.random.default_rng(0).choice(len(nz), min(150_000, len(nz)), replace=False)]
    y = M.ravel()[idx].astype(float)
    if y.sum() < 10:
        return np.nan
    X = np.stack([ctx["In"].ravel()[idx], ctx["In3"].ravel()[idx], ctx["S"].ravel()[idx]], 1)
    X = (X - X.mean(0)) / (X.std(0) + 1e-6)
    X = np.concatenate([X, X ** 2, np.ones((len(X), 1))], 1)
    wv = np.zeros(X.shape[1])
    p0 = y.mean()
    wv[-1] = np.log(p0 / (1 - p0))
    for _ in range(15):  # Newton / IRLS
        z = X @ wv
        p = 1 / (1 + np.exp(-z))
        g = X.T @ (y - p)
        H = (X * (p * (1 - p))[:, None]).T @ X + 1e-3 * np.eye(X.shape[1])
        wv += np.linalg.solve(H, g)
    p = np.clip(1 / (1 + np.exp(-(X @ wv))), 1e-6, 1 - 1e-6)
    ll = (y * np.log(p) + (1 - y) * np.log(1 - p)).mean()
    ll0 = p0 * np.log(p0) + (1 - p0) * np.log(1 - p0)
    return (ll - ll0) / -ll0  # McFadden pseudo-R2
