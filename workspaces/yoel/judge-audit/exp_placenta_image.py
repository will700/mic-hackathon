# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs"]
# ///
"""Placenta Voxel-Level Image-Coupled Consensus & Error Map Lab (zero label tuning!).
Tests whether adding pure-core self-supervised voxel image likelihood P(I_v | tissue vs bg)
improves Placenta ranking (WL011, WL019), WL006/WL007 sanity, and spatial error map recall @ 5%/10%/20%!
"""
import glob, os, pathlib, sys, time
import numpy as np
import scipy.ndimage as ndi
from scipy.stats import spearmanr
import tifffile

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "shared/app"))
from mask_inbox.judge import checks, prepare, CFG


def fast_recalls(err_map: np.ndarray, wrong: np.ndarray, fracs=(0.05, 0.10, 0.20)):
    n_wrong = int(wrong.sum())
    if n_wrong == 0:
        return {f: np.nan for f in fracs}
    m = np.asarray(err_map, dtype=np.float32).ravel()
    w = np.asarray(wrong, dtype=bool).ravel()
    n = len(m)
    bins = np.clip((np.nan_to_num(m, nan=0.0) * 1000.0).astype(np.int32), 0, 1000)
    tot_h = np.bincount(bins, minlength=1001).astype(np.float64)
    wrg_h = np.bincount(bins, weights=w, minlength=1001).astype(np.float64)
    out = {}
    for f in fracs:
        budget = f * n; got_w = 0.0
        for b in range(1000, -1, -1):
            cnt = tot_h[b]
            if cnt == 0: continue
            if budget >= cnt: got_w += wrg_h[b]; budget -= cnt
            else: got_w += wrg_h[b] * (budget / cnt); break
        out[f] = float(got_w / n_wrong)
    return out


def dice_bin(a, b):
    s = int(a.sum()) + int(b.sum())
    return float(2 * int((a & b).sum()) / s) if s else 1.0


def voxel_image_posterior(img_h: np.ndarray, ms_h: list[np.ndarray], fits: np.ndarray) -> np.ndarray:
    """Learn pure-core tissue vs background Gaussian from image-fit-weighted consensus >= 0.75 vs <= 0.15!"""
    w = np.clip(fits, 1e-3, None) ** 4
    cons = sum(wi * (m > 0).astype(np.float32) for wi, m in zip(w, ms_h)) / max(float(w.sum()), 1e-9)
    ctx = checks.features(img_h, (1, 1, 1))
    F = np.stack([ctx[k].ravel() for k in ("g1", "g4", "lstd", "grad")], 1).astype(np.float64)
    F = (F - F.mean(0)) / (F.std(0) + 1e-6)

    fg_core = ndi.binary_erosion(cons >= 0.75, iterations=1).ravel()
    bg_core = ndi.binary_erosion(cons <= 0.15, iterations=1).ravel()
    if fg_core.sum() < 50: fg_core = (cons >= 0.5).ravel()
    if bg_core.sum() < 50: bg_core = (cons < 0.2).ravel()
    if fg_core.sum() < 20 or bg_core.sum() < 20:
        return cons

    rng = np.random.default_rng(0)
    def fit_gauss(mask_idx):
        p = np.flatnonzero(mask_idx)
        if len(p) > 30000:
            p = rng.choice(p, 30000, replace=False)
        Z = F[p]
        mu = Z.mean(0)
        C = np.atleast_2d(np.cov(Z.T)) + 1e-2 * np.eye(4)
        return mu, np.linalg.inv(C), np.linalg.slogdet(C)[1]

    mu1, ci1, ld1 = fit_gauss(fg_core)
    mu0, ci0, ld0 = fit_gauss(bg_core)
    d1 = F - mu1; ll1 = -0.5 * (np.einsum("ij,jk,ik->i", d1, ci1, d1) + ld1)
    d0 = F - mu0; ll0 = -0.5 * (np.einsum("ij,jk,ik->i", d0, ci0, d0) + ld0)
    # Include soft prior from consensus fg fraction
    pi = float(np.clip(cons.mean(), 0.05, 0.95))
    logit = (ll1 - ll0) + np.log(pi / (1.0 - pi))
    p_img = (1.0 / (1.0 + np.exp(-np.clip(logit, -15, 15)))).reshape(img_h.shape).astype(np.float32)
    return p_img


root = REPO / "data/placenta/Hackathon"
cfg = CFG["placenta"]

for vol_id in ("WL011", "WL019", "WL006", "WL007"):
    t0 = time.perf_counter()
    img = tifffile.imread(glob.glob(str(root / f"image/{vol_id}.tif*"))[0])
    segs = sorted(glob.glob(str(root / f"segmentations/{vol_id}_pred_*.tif*")))
    ms_raw = [tifffile.imread(p) > 0 for p in segs]
    img_h, ms_h = prepare(img, ms_raw, cfg, False)
    n = len(ms_h)

    gt_p = glob.glob(str(root / f"sample_groundtruth/{vol_id}_gt.tif*"))
    gt_h = (tifffile.imread(gt_p[0])[::2, ::2, ::2][:img_h.shape[0], :img_h.shape[1], :img_h.shape[2]] > 0) if gt_p else None
    dices = np.array([dice_bin(m > 0, gt_h) for m in ms_h]) if gt_h is not None else None

    ctx = checks.features(img_h, cfg["spacing"])
    fits = np.array([checks.fit_self(m, ctx, stride=2)["value"] for m in ms_h])
    w = np.clip(fits, 1e-3, None) ** 4
    p_img = voxel_image_posterior(img_h, ms_h, fits)

    # Compute LOO scores & error maps
    sc_shipped, sc_ic_vote, sc_ic_soft = [], [], []
    rec_unw, rec_wdis, rec_ic = {0.05: [], 0.10: []}, {0.05: [], 0.10: []}, {0.05: [], 0.10: []}
    for i in range(n):
        rest_idx = [j for j in range(n) if j != i]
        mi = (ms_h[i] > 0)
        # LOO weighted vote
        w_sum = sum(w[j] for j in rest_idx)
        cons_i = sum(w[j] * (ms_h[j] > 0).astype(np.float32) for j in rest_idx) / max(float(w_sum), 1e-9)
        unw_dis = np.mean([(ms_h[j] > 0) != mi for j in rest_idx], axis=0, dtype=np.float32)

        # 1. Shipped: Dice with (cons_i >= 1/3)
        v_sh = cons_i >= (1.0 / 3.0)
        sc_shipped.append(dice_bin(mi, v_sh))

        # 2. Image-Coupled Vote: a voxel is foreground if (cons_i >= 1/3) OR (cons_i >= 0.15 and p_img >= 0.65)
        #    and background if (cons_i < 0.7 and p_img < 0.25) — Bayesian soft fusion!
        #    Even cleaner: fuse log-odds of cons_i (shifted for 1/3 under-seg prior) + 0.5 * p_img!
        p_fused = np.clip(0.75 * cons_i + 0.25 * p_img, 0.0, 1.0)
        v_ic = p_fused >= (1.0 / 3.0)
        sc_ic_vote.append(dice_bin(mi, v_ic))
        # Soft expected Dice against p_fused!
        sc_ic_soft.append(float(2.0 * p_fused[mi].sum() / max(mi.sum() + p_fused.sum(), 1e-9)))

        if gt_h is not None:
            wrong = mi ^ gt_h
            mp_wdis = np.abs(mi.astype(np.float32) - cons_i)
            mp_ic = np.abs(mi.astype(np.float32) - p_fused)
            for mp, store in ((unw_dis, rec_unw), (mp_wdis, rec_wdis), (mp_ic, rec_ic)):
                rc = fast_recalls(mp, wrong, fracs=(0.05, 0.10))
                store[0.05].append(rc[0.05]); store[0.10].append(rc[0.10])

    dt = time.perf_counter() - t0
    if dices is not None:
        print(f"\n=== {vol_id} ({dt:.1f}s) ===", flush=True)
        print(f"  Shipped (fitw>=1/3)      : Spear={spearmanr(sc_shipped, dices).statistic:.3f} Lost={dices.max()-dices[np.argmax(sc_shipped)]:.4f} | UnwMap @5%={100*np.mean(rec_unw[0.05]):.1f}% @10%={100*np.mean(rec_unw[0.10]):.1f}%", flush=True)
        print(f"  Image-Coupled Vote       : Spear={spearmanr(sc_ic_vote, dices).statistic:.3f} Lost={dices.max()-dices[np.argmax(sc_ic_vote)]:.4f} | WDisMap @5%={100*np.mean(rec_wdis[0.05]):.1f}% @10%={100*np.mean(rec_wdis[0.10]):.1f}%", flush=True)
        print(f"  Image-Coupled Soft Dice  : Spear={spearmanr(sc_ic_soft, dices).statistic:.3f} Lost={dices.max()-dices[np.argmax(sc_ic_soft)]:.4f} | IC-Map  @5%={100*np.mean(rec_ic[0.05]):.1f}% @10%={100*np.mean(rec_ic[0.10]):.1f}%", flush=True)
    else:
        sizes = np.array([float((m > 0).mean()) for m in ms_h])
        print(f"\n=== {vol_id} SANITY ({dt:.1f}s) ===", flush=True)
        for nm, sc in (("Shipped", sc_shipped), ("IC-Vote", sc_ic_vote), ("IC-Soft", sc_ic_soft)):
            top2 = np.argsort(-np.array(sc))[:2]
            print(f"  {nm:12s}: top2 sizes = {sizes[top2].round(3)} (big_first={bool((sizes[top2]>0.5).all())})", flush=True)
