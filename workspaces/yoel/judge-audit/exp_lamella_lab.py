# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "scikit-learn", "tifffile", "imagecodecs"]
# ///
"""Rapid Lamella Breakthrough Lab (132 dev images, 42 sequences, 5 grouped folds; holdout strictly untouched).

Tests principled, zero-label, self-supervised per-image scoring methods on the 4-mask proofread-first task
and 4-mask full ranking:
  0. Baseline: exact shipped energy_l1 + one-piece(lamella)
  1. Ablations of energy_l1: deterministic full stats, no np.roll bug, border weights, crack penalty fixes, class priors
  2. Normalization fixes for 16-bit: robust IQR / rank-quantile / log / CLAHE-like local z-score
  3. Richer multi-scale features: fine-scale (raw, g1, g2, g4, g8, sd1, sd3, grad1)
  4. Local appearance models: boundary-band agreed training, per-component local Gaussian, spatial (y,x) augmented QDA/kNN/GBDT
  5. Random Walker (Grady 2006) anisotropic diffusion label propagation from agreed seeds!
  6. GrabCut / Contrast-sensitive CRF boundary energy!
  7. Topological physics tie-breakers / soft penalties (one-piece lamella, one-piece Pt, non-crack holes)
"""
import csv, json, pathlib, sys, time
import numpy as np
import scipy.ndimage as ndi
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.stats import spearmanr
import tifffile

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "shared/app"))
from mask_inbox.judge import checks, prepare, CFG

split = json.loads((REPO / "shared/splits/lamella_split.json").read_text())
dev_ids = sorted(split["dev"])
cluster_of = {iid: c["cluster_id"] for c in split["clusters"] for iid in c["ids"]}
bits_of = {iid: c["bits"] for c in split["clusters"] for iid in c["ids"]}
fold_of = {iid: int(f.split("_")[1]) for f, ids in split["dev_folds"].items() for iid in ids}
data_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/data.csv"))}
key_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/key.csv"))}
root = REPO / "data/fibsem"


def load_dev_cases():
    t0 = time.perf_counter()
    cases = []
    cfg = CFG["lamella"]
    for iid in dev_ids:
        row, krow = data_rows[iid], key_rows[iid]
        raw = tifffile.imread(root / row["image"])
        if raw.ndim == 3:
            raw = raw[..., 0]
        slots = ["A", "B", "C", "D"]
        ms_raw = [tifffile.imread(root / row[f"label_{s}"]) for s in slots]
        roles = [krow[s] for s in slots]
        seed = int(iid.split("_")[1]) * 7919 + 13
        perm = np.random.default_rng(seed).permutation(4)
        ms_raw = [ms_raw[i] for i in perm]
        roles = [roles[i] for i in perm]
        p_idx = roles.index("proofread")

        # Half-res raw float (before percentile clip!)
        a = raw.astype(np.float32)
        h, w = (a.shape[0] // 2) * 2, (a.shape[1] // 2) * 2
        raw_half = a[:h, :w].reshape(h // 2, 2, w // 2, 2).mean((1, 3))
        img_shipped, ms = prepare(raw, ms_raw, cfg, True)

        # Full-res topological stats (cheap to precompute once!)
        l_lam = np.array([checks.loose(m, 2) for m in ms_raw])
        l_pt = np.array([checks.loose(m, 1) for m in ms_raw])
        # Accuracies vs proofread
        truth = ms_raw[p_idx]
        accs = np.array([float((m == truth).mean()) for m in ms_raw])
        # Pairwise agreement (half-res)
        agree = np.array([float(np.mean([(ms[i] == ms[j]).mean() for j in range(4) if j != i])) for i in range(4)])

        cases.append(dict(
            iid=iid, cl=cluster_of[iid], bits=bits_of[iid], fold=fold_of[iid],
            p_idx=p_idx, raw_half=raw_half, img=img_shipped, ms=ms,
            l_lam=l_lam, l_pt=l_pt, accs=accs, agree=agree,
        ))
    print(f"Loaded {len(cases)} dev cases in {time.perf_counter() - t0:.1f}s", flush=True)
    return cases


def proper_border(lab: np.ndarray) -> int:
    return int((lab[1:, :] != lab[:-1, :]).sum() + (lab[:, 1:] != lab[:, :-1]).sum())


def apply_one_piece(scores: np.ndarray, l_lam: np.ndarray, thresh: float = 0.001) -> np.ndarray:
    br = l_lam > thresh
    if br.any() and not br.all():
        s = scores.copy()
        mn, mx = s.min(), s.max()
        span = max(mx - mn, 1.0)
        s[br] -= 10.0 * span + 1e6
        return s
    return scores


def eval_scores(name: str, cases: list[dict], score_fn, use_one_piece: bool = True, agree_rest: bool = False):
    t0 = time.perf_counter()
    hits_all, hits_8, hits_16 = [], [], []
    seq_all, seq_8, seq_16 = {}, {}, {}
    sp_all = {}
    for c in cases:
        sc = np.asarray(score_fn(c), dtype=np.float64)
        if use_one_piece:
            sc = apply_one_piece(sc, c["l_lam"])
        top = int(np.argmax(sc))
        hit = int(top == c["p_idx"])
        hits_all.append(hit)
        seq_all.setdefault(c["cl"], []).append(hit)
        if c["bits"] == 8:
            hits_8.append(hit); seq_8.setdefault(c["cl"], []).append(hit)
        else:
            hits_16.append(hit); seq_16.setdefault(c["cl"], []).append(hit)

        if agree_rest:
            rank_sc = c["agree"].copy()
            rank_sc[top] = rank_sc.max() + 1.0
        else:
            rank_sc = sc
        r = spearmanr(rank_sc, c["accs"]).statistic
        sp_all.setdefault(c["cl"], []).append(0.0 if np.isnan(r) else float(r))

    dt = time.perf_counter() - t0
    s_all = 100 * np.mean([np.mean(v) for v in seq_all.values()])
    s_8 = 100 * np.mean([np.mean(v) for v in seq_8.values()])
    s_16 = 100 * np.mean([np.mean(v) for v in seq_16.values()])
    sp_seq = np.mean([np.mean(v) for v in sp_all.values()])
    print(f"  {name:44s} | Img={100*np.mean(hits_all):5.1f}% Seq={s_all:5.1f}% | "
          f"8b={100*np.mean(hits_8):5.1f}%({s_8:5.1f}%) 16b={100*np.mean(hits_16):5.1f}%({s_16:5.1f}%) | "
          f"Sp={sp_seq:.3f} | {dt:.1f}s", flush=True)
    return s_all, s_8, s_16, sp_seq


# -------- METHOD DEFINITIONS --------

def m_shipped(c):
    return checks.energy(c["img"], c["ms"])


def make_energy_variant(
    norm="p1_99", scales="orig", det=True, no_roll=True,
    lam_bd=1.0, missing_pen=-1e9, use_prior=False, band_radius=0,
    spatial_w=0.0, crf_beta=0.0, crack_dark_guard=False,
):
    def fn(c):
        if norm == "p1_99":
            img = c["img"]
        elif norm == "p5_95":
            a = c["raw_half"]
            lo, hi = np.percentile(a, [5, 95])
            img = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
        elif norm == "iqr":
            a = c["raw_half"]
            q25, q50, q75 = np.percentile(a, [25, 50, 75])
            img = np.clip((a - q50) / (q75 - q25 + 1e-9), -4, 4)
        elif norm == "rank":
            a = c["raw_half"]
            order = np.argsort(a.ravel())
            rk = np.empty_like(order, dtype=np.float32)
            rk[order] = np.linspace(0, 1, len(order), dtype=np.float32)
            img = rk.reshape(a.shape)
        elif norm == "local_z":
            a = c["img"]
            m32 = ndi.gaussian_filter(a, 32)
            s32 = np.sqrt(np.maximum(ndi.gaussian_filter(a * a, 32) - m32 * m32, 0)) + 0.05
            img = np.clip((a - m32) / s32, -4, 4)

        ms = c["ms"]
        H, W = img.shape
        if scales == "orig":
            m3 = ndi.gaussian_filter(img, 3)
            sd3 = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 3) - m3 * m3, 0))
            feats = [m3, ndi.gaussian_filter(img, 8), np.log(sd3 + 1e-3)]
        elif scales == "fine":
            g1 = ndi.gaussian_filter(img, 1)
            m3 = ndi.gaussian_filter(img, 3)
            sd1 = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 1) - g1 * g1, 0))
            sd3 = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 3) - m3 * m3, 0))
            grad1 = ndi.gaussian_gradient_magnitude(img, 1.0)
            feats = [img, g1, m3, ndi.gaussian_filter(img, 8), np.log(sd1 + 1e-3), np.log(sd3 + 1e-3), np.log(grad1 + 1e-3)]
        elif scales == "mid":
            g1 = ndi.gaussian_filter(img, 1)
            m3 = ndi.gaussian_filter(img, 3)
            sd3 = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 3) - m3 * m3, 0))
            feats = [g1, m3, ndi.gaussian_filter(img, 8), np.log(sd3 + 1e-3)]

        if spatial_w > 0:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            feats.extend([spatial_w * (yy / H), spatial_w * (xx / W)])

        F = np.stack(feats, -1).reshape(-1, len(feats)).astype(np.float64)
        F = (F - F.mean(0)) / (F.std(0) + 1e-6)
        D = F.shape[1]

        L = np.stack([m.ravel() for m in ms], 1).astype(int)
        agree = (L == L[:, :1]).all(1)
        disp = ~agree
        if not disp.any():
            return np.zeros(len(ms))

        if band_radius > 0:
            disp_2d = disp.reshape(H, W)
            band = ndi.binary_dilation(disp_2d, iterations=band_radius) & (~disp_2d)
            train_mask = band.ravel()
        else:
            train_mask = agree

        # Only need to score DISPUTED pixels! (Agreed pixels cancel identically across all masks!)
        F_disp = F[disp]
        L_disp = L[disp]
        ll = np.full((len(F_disp), 5), missing_pen, dtype=np.float64)
        rng = np.random.default_rng(0)

        # Estimate agreed counts for priors
        total_train = max(int(train_mask.sum()), 1)
        lam_mean_img = float(img.ravel()[agree & (L[:, 0] == 2)].mean()) if (agree & (L[:, 0] == 2)).any() else 0.5
        lam_std_img = float(img.ravel()[agree & (L[:, 0] == 2)].std()) + 1e-3 if (agree & (L[:, 0] == 2)).any() else 0.1

        for k in range(5):
            p = np.flatnonzero(train_mask & (L[:, 0] == k))
            if len(p) < 20 and band_radius > 0:
                p = np.flatnonzero(agree & (L[:, 0] == k))
            if len(p) < 20:
                continue
            if det:
                Z = F[p]
            else:
                Z = F[rng.choice(p, min(4000, len(p)), replace=False)]
            mu = Z.mean(0)
            C = np.atleast_2d(np.cov(Z.T)) + 1e-3 * np.eye(D)
            Ci = np.linalg.inv(C)
            dd = F_disp - mu
            val = -0.5 * (np.einsum("ij,jk,ik->i", dd, Ci, dd) + np.linalg.slogdet(C)[1])
            if use_prior:
                val += np.log((len(p) + 1.0) / (total_train + 5.0))
            ll[:, k] = val

        if crack_dark_guard and (ll[:, 3] == missing_pen).all():
            # Real cracks inside lamella are notably darker than lamella!
            # Penalize bright "cracks" strongly, allow genuinely dark cracks modestly
            pix_i = img.ravel()[disp]
            z_dark = (pix_i - lam_mean_img) / lam_std_img  # negative = darker than lamella
            # If darker than lamella by > 1.5 std, mild penalty (-3); else strong penalty (-15)
            ll[:, 3] = np.where(z_dark < -1.5, -3.0, -15.0)

        lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
        idx = np.arange(len(L_disp))

        # Pairwise / border term
        if crf_beta > 0:
            dv = (img[1:, :] - img[:-1, :]) ** 2
            dh = (img[:, 1:] - img[:, :-1]) ** 2
            s2 = float(0.5 * (dv.mean() + dh.mean())) + 1e-6
            wv = np.exp(-crf_beta * dv / s2)
            wh = np.exp(-crf_beta * dh / s2)
            def bd_fn(m):
                return float(wv[m[1:, :] != m[:-1, :]].sum() + wh[m[:, 1:] != m[:, :-1]].sum())
        elif no_roll:
            bd_fn = proper_border
        else:
            bd_fn = lambda m: int(((m != np.roll(m, 1, 0)) | (m != np.roll(m, 1, 1))).sum())

        return np.array([float(lp[idx, L_disp[:, a]].sum() - lam_bd * bd_fn(ms[a])) for a in range(len(ms))])
    return fn


def make_random_walker(beta=100.0, use_grad=False, lam_bd=0.0, log_score=True, norm="p1_99"):
    """Exact Random Walker (Grady 2006) harmonic label propagation on ONLY the disputed pixels!"""
    def fn(c):
        if norm == "p1_99":
            img = c["img"].astype(np.float64)
        elif norm == "rank":
            a = c["raw_half"]
            order = np.argsort(a.ravel())
            rk = np.empty_like(order, dtype=np.float64)
            rk[order] = np.linspace(0, 1, len(order))
            img = rk.reshape(a.shape)
        elif norm == "iqr":
            a = c["raw_half"]
            q25, q50, q75 = np.percentile(a, [25, 50, 75])
            img = np.clip((a - q50) / (q75 - q25 + 1e-9), -4, 4).astype(np.float64)

        ms = c["ms"]
        H, W = img.shape
        L = np.stack([m for m in ms], 0)  # (4, H, W)
        agree = (L == L[:1]).all(0)
        disp = ~agree
        n_disp = int(disp.sum())
        if n_disp == 0:
            return np.zeros(len(ms))

        # Map each disputed pixel to [0..n_disp-1], agreed pixels to -1
        disp_id = np.full((H, W), -1, dtype=np.int32)
        disp_id[disp] = np.arange(n_disp, dtype=np.int32)
        agreed_lab = L[0]

        # Build edges touching at least one disputed pixel (4-neighbor)
        rows, cols, vals = [], [], []
        rhs = np.zeros((n_disp, 5), dtype=np.float64)
        diag = np.zeros(n_disp, dtype=np.float64)

        # Normalize edge intensity scale locally on edges touching disp
        if use_grad:
            g1 = ndi.gaussian_filter(img, 1.0)
            feat = g1
        else:
            feat = img

        for dy, dx in ((1, 0), (0, 1)):
            if dy == 1:
                u_id, v_id = disp_id[:-1, :], disp_id[1:, :]
                df = (feat[:-1, :] - feat[1:, :]) ** 2
                u_lab, v_lab = agreed_lab[:-1, :], agreed_lab[1:, :]
            else:
                u_id, v_id = disp_id[:, :-1], disp_id[:, 1:]
                df = (feat[:, :-1] - feat[:, 1:]) ** 2
                u_lab, v_lab = agreed_lab[:, :-1], agreed_lab[:, 1:]

            mask_e = (u_id >= 0) | (v_id >= 0)
            ui, vi = u_id[mask_e], v_id[mask_e]
            d2 = df[mask_e]
            scale = float(np.median(d2)) + 1e-6
            w = np.exp(-beta * d2 / max(scale, 1e-4)) + 1e-6

            # Case 1: both disputed
            both = (ui >= 0) & (vi >= 0)
            if both.any():
                u_b, v_b, w_b = ui[both], vi[both], w[both]
                rows.extend([u_b, v_b])
                cols.extend([v_b, u_b])
                vals.extend([-w_b, -w_b])
                np.add.at(diag, u_b, w_b)
                np.add.at(diag, v_b, w_b)

            # Case 2: u disputed, v agreed
            u_only = (ui >= 0) & (vi < 0)
            if u_only.any():
                u_o, vl_o, w_o = ui[u_only], v_lab[mask_e][u_only], w[u_only]
                np.add.at(diag, u_o, w_o)
                np.add.at(rhs, (u_o, vl_o), w_o)

            # Case 3: v disputed, u agreed
            v_only = (vi >= 0) & (ui < 0)
            if v_only.any():
                v_o, ul_o, w_o = vi[v_only], u_lab[mask_e][v_only], w[v_only]
                np.add.at(diag, v_o, w_o)
                np.add.at(rhs, (v_o, ul_o), w_o)

        rows.append(np.arange(n_disp, dtype=np.int32))
        cols.append(np.arange(n_disp, dtype=np.int32))
        vals.append(diag + 1e-9)
        A = sp.csc_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n_disp, n_disp))

        # Solve for classes present on the boundary
        probs = np.zeros((n_disp, 5), dtype=np.float64)
        lu = spla.splu(A)
        for k in range(5):
            if rhs[:, k].any():
                probs[:, k] = np.clip(lu.solve(rhs[:, k]), 0.0, 1.0)
        probs = probs / (probs.sum(1, keepdims=True) + 1e-12)

        L_disp = L[:, disp]  # (4, n_disp)
        idx = np.arange(n_disp)
        scores = []
        for a in range(len(ms)):
            p_a = probs[idx, L_disp[a]]
            if log_score:
                sc = float(np.log(p_a + 1e-4).sum())
            else:
                sc = float(p_a.sum())
            if lam_bd != 0:
                sc -= lam_bd * proper_border(ms[a])
            scores.append(sc)
        return np.array(scores)
    return fn


def make_local_component_qda(radius=32, lam_bd=1.0, scales="orig", shrink=0.2, norm="p1_99"):
    """Per-disputed-component local Gaussian! Fits appearance from agreed pixels near each disputed patch."""
    def fn(c):
        if norm == "p1_99":
            img = c["img"]
        elif norm == "rank":
            a = c["raw_half"]
            order = np.argsort(a.ravel())
            rk = np.empty_like(order, dtype=np.float32)
            rk[order] = np.linspace(0, 1, len(order), dtype=np.float32)
            img = rk.reshape(a.shape)
        ms = c["ms"]
        H, W = img.shape
        if scales == "orig":
            m3 = ndi.gaussian_filter(img, 3)
            sd3 = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 3) - m3 * m3, 0))
            F = np.stack([m3, ndi.gaussian_filter(img, 8), np.log(sd3 + 1e-3)], -1).astype(np.float64)
        else:
            g1 = ndi.gaussian_filter(img, 1)
            m3 = ndi.gaussian_filter(img, 3)
            sd3 = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 3) - m3 * m3, 0))
            F = np.stack([g1, m3, ndi.gaussian_filter(img, 8), np.log(sd3 + 1e-3)], -1).astype(np.float64)
        D = F.shape[-1]
        F_flat = F.reshape(-1, D)
        F_flat = (F_flat - F_flat.mean(0)) / (F_flat.std(0) + 1e-6)
        F = F_flat.reshape(H, W, D)

        L = np.stack(ms, 0)  # (4, H, W)
        agree = (L == L[:1]).all(0)
        disp = ~agree
        if not disp.any():
            return np.zeros(len(ms))

        # Global class stats as fallback/shrinkage target
        g_mu, g_C = {}, {}
        for k in range(5):
            m_k = agree & (L[0] == k)
            if m_k.sum() >= 20:
                Z = F[m_k]
                g_mu[k] = Z.mean(0)
                g_C[k] = np.atleast_2d(np.cov(Z.T)) + 1e-3 * np.eye(D)

        # Connected components of disputed pixels
        comp_lab, n_comp = ndi.label(disp, np.ones((3, 3), int))
        slices = ndi.find_objects(comp_lab)
        scores = np.zeros(len(ms), dtype=np.float64)

        for cid, sl in enumerate(slices, 1):
            y0, y1 = max(0, sl[0].start - radius), min(H, sl[0].stop + radius)
            x0, x1 = max(0, sl[1].start - radius), min(W, sl[1].stop + radius)
            sub_comp = (comp_lab[y0:y1, x0:x1] == cid)
            sub_agree = agree[y0:y1, x0:x1]
            sub_F = F[y0:y1, x0:x1]
            sub_L0 = L[0, y0:y1, x0:x1]

            F_c = sub_F[sub_comp]  # (m, D)
            ll = np.full((len(F_c), 5), -1e9, dtype=np.float64)
            for k in range(5):
                if k not in g_mu:
                    continue
                loc_k = sub_agree & (sub_L0 == k)
                n_loc = int(loc_k.sum())
                if n_loc >= 30:
                    Z = sub_F[loc_k]
                    w_loc = n_loc / (n_loc + 50.0 * shrink)
                    mu = w_loc * Z.mean(0) + (1 - w_loc) * g_mu[k]
                    C_loc = np.atleast_2d(np.cov(Z.T)) + 1e-3 * np.eye(D)
                    C = w_loc * C_loc + (1 - w_loc) * g_C[k]
                else:
                    mu, C = g_mu[k], g_C[k]
                Ci = np.linalg.inv(C)
                dd = F_c - mu
                ll[:, k] = -0.5 * (np.einsum("ij,jk,ik->i", dd, Ci, dd) + np.linalg.slogdet(C)[1])

            lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
            idx = np.arange(len(F_c))
            for a in range(len(ms)):
                la = L[a, y0:y1, x0:x1][sub_comp]
                scores[a] += float(lp[idx, la].sum())

        if lam_bd != 0:
            for a in range(len(ms)):
                scores[a] -= lam_bd * proper_border(ms[a])
        return scores
    return fn


if __name__ == "__main__":
    cases = load_dev_cases()
    print("\n--- 1. BASELINE & ENERGY_L1 ABLATIONS ---")
    eval_scores("00. shipped energy_l1 (no one-piece)", cases, m_shipped, use_one_piece=False)
    eval_scores("01. shipped energy_l1 + one-piece", cases, m_shipped, use_one_piece=True)
    eval_scores("02. shipped + one-piece + agree_rest", cases, m_shipped, use_one_piece=True, agree_rest=True)
    eval_scores("03. det + no_roll (lam_bd=1.0)", cases, make_energy_variant(det=True, no_roll=True, lam_bd=1.0))
    eval_scores("04. det + no_roll (lam_bd=0.0, NO border)", cases, make_energy_variant(det=True, no_roll=True, lam_bd=0.0))
    eval_scores("05. det + no_roll (lam_bd=0.5)", cases, make_energy_variant(det=True, no_roll=True, lam_bd=0.5))
    eval_scores("06. det + no_roll (lam_bd=2.0)", cases, make_energy_variant(det=True, no_roll=True, lam_bd=2.0))
    eval_scores("07. det + no_roll (lam_bd=4.0)", cases, make_energy_variant(det=True, no_roll=True, lam_bd=4.0))
    eval_scores("08. det + no_roll + class_prior", cases, make_energy_variant(det=True, no_roll=True, use_prior=True))
    eval_scores("09. det + missing_pen=-10 (no -1e9 cliff)", cases, make_energy_variant(missing_pen=-10.0))
    eval_scores("10. det + crack_dark_guard", cases, make_energy_variant(crack_dark_guard=True))

    print("\n--- 2. NORMALIZATION & MULTI-SCALE FEATURES ---")
    eval_scores("11. norm=p5_95", cases, make_energy_variant(norm="p5_95"))
    eval_scores("12. norm=iqr", cases, make_energy_variant(norm="iqr"))
    eval_scores("13. norm=rank (histogram eq)", cases, make_energy_variant(norm="rank"))
    eval_scores("14. norm=local_z", cases, make_energy_variant(norm="local_z"))
    eval_scores("15. scales=mid (g1,g3,g8,logsd3)", cases, make_energy_variant(scales="mid"))
    eval_scores("16. scales=fine (raw,g1,g3,g8,sd1,sd3,gr1)", cases, make_energy_variant(scales="fine"))
    eval_scores("17. scales=fine + lam_bd=0", cases, make_energy_variant(scales="fine", lam_bd=0.0))
    eval_scores("18. scales=fine + crf_beta=1.0", cases, make_energy_variant(scales="fine", crf_beta=1.0, lam_bd=1.0))
    eval_scores("19. scales=orig + crf_beta=1.0", cases, make_energy_variant(scales="orig", crf_beta=1.0, lam_bd=1.0))
    eval_scores("20. scales=orig + crf_beta=2.0", cases, make_energy_variant(scales="orig", crf_beta=2.0, lam_bd=2.0))

    print("\n--- 3. LOCAL APPEARANCE & SPATIAL ADAPTATION ---")
    eval_scores("21. band_radius=20 (near-disputed agreed)", cases, make_energy_variant(band_radius=20))
    eval_scores("22. band_radius=40", cases, make_energy_variant(band_radius=40))
    eval_scores("23. band_radius=20 + fine", cases, make_energy_variant(band_radius=20, scales="fine"))
    eval_scores("24. spatial_w=0.5 (orig + y,x)", cases, make_energy_variant(spatial_w=0.5))
    eval_scores("25. spatial_w=1.0 (orig + y,x)", cases, make_energy_variant(spatial_w=1.0))
    eval_scores("26. local_comp_qda r=24 (orig)", cases, make_local_component_qda(radius=24))
    eval_scores("27. local_comp_qda r=48 (orig)", cases, make_local_component_qda(radius=48))
    eval_scores("28. local_comp_qda r=32 (mid)", cases, make_local_component_qda(radius=32, scales="mid"))
    eval_scores("29. local_comp_qda r=32 (rank norm)", cases, make_local_component_qda(radius=32, norm="rank"))

    print("\n--- 4. RANDOM WALKER (ANISOTROPIC DIFFUSION FROM AGREED SEEDS) ---")
    eval_scores("30. RandomWalker beta=10 (log)", cases, make_random_walker(beta=10.0, log_score=True))
    eval_scores("31. RandomWalker beta=50 (log)", cases, make_random_walker(beta=50.0, log_score=True))
    eval_scores("32. RandomWalker beta=200 (log)", cases, make_random_walker(beta=200.0, log_score=True))
    eval_scores("33. RandomWalker beta=50 (exp_acc)", cases, make_random_walker(beta=50.0, log_score=False))
    eval_scores("34. RandomWalker beta=50 (g1, log)", cases, make_random_walker(beta=50.0, use_grad=True, log_score=True))
    eval_scores("35. RandomWalker beta=50 (rank, log)", cases, make_random_walker(beta=50.0, norm="rank", log_score=True))
    eval_scores("36. RandomWalker beta=50 + lam_bd=1", cases, make_random_walker(beta=50.0, lam_bd=1.0, log_score=True))
