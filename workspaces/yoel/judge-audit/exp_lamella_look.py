# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "scikit-learn", "tifffile", "imagecodecs"]
# ///
"""Disciplined Lamella Lab: runs STRICTLY on the 65 `look` images (21 sequences) from Fred's split.
NEVER reads `check` (67 imgs / 21 seqs) or `holdout` (37 imgs / 15 seqs).

Tests high-conviction, first-principles label-free methods:
  - Majority-agreed (>=2 masks) class fallback (fixes unanimous-agreement real-crack erasure)
  - Pure-core interior erosion (removes boundary-blur contamination from Gaussian fit)
  - Multimodal GMM (2-3 components per class) & Appearance-only k-NN
  - Robust IQR normalization + noise-adaptive multi-scale features
  - Exact Random Walker (Grady 2006) from agreed seeds
  - Topological physics (one-piece lamella, one-piece Pt, non-crack holes)
"""
import csv, json, pathlib, sys, time
import numpy as np
import scipy.ndimage as ndi
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.spatial import cKDTree
from scipy.stats import spearmanr
from sklearn.mixture import GaussianMixture
import tifffile

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "shared/app"))
from mask_inbox.judge import checks, prepare, CFG


def load_split_ids(which: str = "look"):
    split = json.loads((REPO / "shared/splits/lamella_split.json").read_text())
    dev_set = set(split["dev"])
    cl_half = {r["sequence"]: r["half"] for r in csv.DictReader(open(REPO / "workspaces/fred/failures/split.csv"))}
    ids, cluster_of, bits_of = [], {}, {}
    for c in split["clusters"]:
        cid = c["cluster_id"]
        if cl_half.get(cid) != which:
            continue
        for iid in c["ids"]:
            assert iid in dev_set, f"Leak guard: {iid} not in dev!"
            ids.append(iid)
            cluster_of[iid] = cid
            bits_of[iid] = c["bits"]
    return sorted(ids), cluster_of, bits_of


def load_cases(which: str = "look"):
    t0 = time.perf_counter()
    ids, cluster_of, bits_of = load_split_ids(which)
    data_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/data.csv"))}
    key_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/key.csv"))}
    root = REPO / "data/fibsem"
    cfg = CFG["lamella"]

    cases = []
    for iid in ids:
        row, krow = data_rows[iid], key_rows[iid]
        raw = tifffile.imread(root / row["image"])
        if raw.ndim == 3: raw = raw[..., 0]
        ms_raw = [tifffile.imread(root / row[f"label_{s}"]) for s in "ABCD"]
        roles = [krow[s] for s in "ABCD"]
        seed = int(iid.split("_")[1]) * 7919 + 13
        perm = np.random.default_rng(seed).permutation(4)
        ms_raw = [ms_raw[i] for i in perm]
        roles = [roles[i] for i in perm]
        p_idx = roles.index("proofread")

        a = raw.astype(np.float32)
        h, w = (a.shape[0] // 2) * 2, (a.shape[1] // 2) * 2
        raw_half = a[:h, :w].reshape(h // 2, 2, w // 2, 2).mean((1, 3))
        img, ms = prepare(raw, ms_raw, cfg, True)

        # Precompute robust IQR normalized image
        q25, q50, q75 = np.percentile(raw_half, [25, 50, 75])
        img_iqr = np.clip((raw_half - q50) / (q75 - q25 + 1e-9), -4, 4).astype(np.float32)

        # Precompute multi-scale features ONCE for p1_99 and iqr
        def feats(im):
            g1 = ndi.gaussian_filter(im, 1.0)
            m3 = ndi.gaussian_filter(im, 3.0)
            g8 = ndi.gaussian_filter(im, 8.0)
            sd3 = np.sqrt(np.maximum(ndi.gaussian_filter(im * im, 3.0) - m3 * m3, 0.0))
            log_sd3 = np.log(sd3 + 1e-3)
            # Noise estimate via MAD of Laplacian (Donoho & Johnstone 1994)
            lap = ndi.laplace(im)
            sigma_n = float(np.median(np.abs(lap - np.median(lap))) / 0.6745)
            return dict(im=im, g1=g1, m3=m3, g8=g8, log_sd3=log_sd3, sigma_n=sigma_n)

        f_p1 = feats(img)
        f_iqr = feats(img_iqr)

        # Topological stats
        l_lam = np.array([checks.loose(m, 2) for m in ms_raw])
        l_pt = np.array([checks.loose(m, 1) for m in ms_raw])
        holes = np.array([float((ndi.binary_fill_holes(m == 2) & (m != 2) & (m != 3)).sum()) for m in ms])
        truth = ms_raw[p_idx]
        accs = np.array([float((m == truth).mean()) for m in ms_raw])
        agree = np.array([float(np.mean([(ms[i] == ms[j]).mean() for j in range(4) if j != i])) for i in range(4)])

        cases.append(dict(
            iid=iid, cl=cluster_of[iid], bits=bits_of[iid], p_idx=p_idx,
            img=img, img_iqr=img_iqr, ms=ms, f_p1=f_p1, f_iqr=f_iqr,
            l_lam=l_lam, l_pt=l_pt, holes=holes, accs=accs, agree=agree,
        ))
    print(f"Loaded {len(cases)} `{which}` cases ({len(set(c['cl'] for c in cases))} seqs) in {time.perf_counter()-t0:.1f}s", flush=True)
    return cases


def proper_border(lab: np.ndarray) -> int:
    return int((lab[1:, :] != lab[:-1, :]).sum() + (lab[:, 1:] != lab[:, :-1]).sum())


def apply_one_piece(scores: np.ndarray, l_lam: np.ndarray, thresh: float = 0.001) -> np.ndarray:
    br = l_lam > thresh
    if br.any() and not br.all():
        s = scores.copy()
        span = max(float(s.max() - s.min()), 1.0)
        s[br] -= 10.0 * span + 1e6
        return s
    return scores


def eval_method(name: str, cases: list[dict], score_fn, use_one_piece: bool = True, agree_rest: bool = True):
    t0 = time.perf_counter()
    hits_all, hits_8, hits_16 = [], [], []
    seq_all, seq_8, seq_16, sp_seq = {}, {}, {}, {}
    for c in cases:
        sc = np.asarray(score_fn(c), dtype=np.float64)
        if use_one_piece:
            sc = apply_one_piece(sc, c["l_lam"])
        top = int(np.argmax(sc))
        hit = int(top == c["p_idx"])
        hits_all.append(hit); seq_all.setdefault(c["cl"], []).append(hit)
        if c["bits"] == 8:
            hits_8.append(hit); seq_8.setdefault(c["cl"], []).append(hit)
        else:
            hits_16.append(hit); seq_16.setdefault(c["cl"], []).append(hit)
        if agree_rest:
            rk = c["agree"].copy(); rk[top] = rk.max() + 1.0
        else:
            rk = sc
        r = spearmanr(rk, c["accs"]).statistic
        sp_seq.setdefault(c["cl"], []).append(0.0 if np.isnan(r) else float(r))
    dt = time.perf_counter() - t0
    sa = 100 * np.mean([np.mean(v) for v in seq_all.values()])
    s8 = 100 * np.mean([np.mean(v) for v in seq_8.values()])
    s16 = 100 * np.mean([np.mean(v) for v in seq_16.values()])
    spv = float(np.mean([np.mean(v) for v in sp_seq.values()]))
    print(f"  {name:48s} | Img={100*np.mean(hits_all):5.1f}% Seq={sa:5.1f}% | "
          f"8b={100*np.mean(hits_8):5.1f}%({s8:5.1f}%) 16b={100*np.mean(hits_16):5.1f}%({s16:5.1f}%) | "
          f"Sp={spv:.3f} | {dt:4.1f}s", flush=True)
    return sa, s8, s16, spv


def make_core_energy(
    norm="p1", majority_fallback=False, erode_r=0, use_g1=False,
    adaptive_g1_thresh=None, gmm_k=1, knn_k=0, lam_bd=1.0, missing_pen=-1e9,
    pt_one_piece=False, hole_pen=0.0,
):
    def fn(c):
        fd = c["f_p1"] if norm == "p1" else c["f_iqr"]
        ms = c["ms"]
        H, W = fd["im"].shape
        add_g1 = use_g1
        if adaptive_g1_thresh is not None:
            add_g1 = fd["sigma_n"] < adaptive_g1_thresh
        flist = ([fd["g1"]] if add_g1 else []) + [fd["m3"], fd["g8"], fd["log_sd3"]]
        F = np.stack(flist, -1).reshape(-1, len(flist)).astype(np.float64)
        F = (F - F.mean(0)) / (F.std(0) + 1e-6)
        D = F.shape[1]

        L = np.stack([m.ravel() for m in ms], 1).astype(int)  # (N, 4)
        n_masks = L.shape[1]
        agree = (L == L[:, :1]).all(1)
        disp = ~agree
        if not disp.any():
            return np.zeros(n_masks)

        # Pure-core interior mask: erode agreed pixels away from any class border!
        if erode_r > 0:
            ag_2d = agree.reshape(H, W)
            l0_2d = ms[0]
            # Border of agreed label map
            bd = np.zeros((H, W), bool)
            bd[1:, :] |= (l0_2d[1:, :] != l0_2d[:-1, :]); bd[:-1, :] |= (l0_2d[1:, :] != l0_2d[:-1, :])
            bd[:, 1:] |= (l0_2d[:, 1:] != l0_2d[:, :-1]); bd[:, :-1] |= (l0_2d[:, 1:] != l0_2d[:, :-1])
            near_bd = ndi.binary_dilation(bd | (~ag_2d), iterations=erode_r)
            core = (ag_2d & (~near_bd)).ravel()
        else:
            core = agree

        F_disp = F[disp]
        L_disp = L[disp]
        ll = np.full((len(F_disp), 5), missing_pen, dtype=np.float64)

        if knn_k > 0:
            # Appearance-only k-NN on balanced pure-core samples per class!
            rng = np.random.default_rng(0)
            pts_list, lab_list = [], []
            present = []
            for k in range(5):
                p = np.flatnonzero(core & (L[:, 0] == k))
                if len(p) < 20:
                    p = np.flatnonzero(agree & (L[:, 0] == k))
                if len(p) < 20 and majority_fallback:
                    cnt_k = (L == k).sum(1)
                    p = np.flatnonzero(cnt_k >= 2)
                if len(p) < 20:
                    continue
                present.append(k)
                sub = p[rng.choice(len(p), min(1500, len(p)), replace=False)] if len(p) > 1500 else p
                pts_list.append(F[sub])
                lab_list.append(np.full(len(sub), k, dtype=int))
            X_tr = np.vstack(pts_list); y_tr = np.concatenate(lab_list)
            tree = cKDTree(X_tr)
            dists, idxs = tree.query(F_disp, k=knn_k)
            # Distance-weighted class votes
            w = 1.0 / (dists + 1e-3)
            nb_labs = y_tr[idxs]
            probs = np.full((len(F_disp), 5), 1e-6, dtype=np.float64)
            for k in present:
                probs[:, k] = (w * (nb_labs == k)).sum(1) + 1e-4
            for k in range(5):
                if k not in present:
                    probs[:, k] = 0.0
            # Handle absent classes with missing_pen
            lp = np.full((len(F_disp), 5), missing_pen, dtype=np.float64)
            p_sum = probs.sum(1, keepdims=True) + 1e-12
            for k in present:
                lp[:, k] = np.log(probs[:, k] / p_sum[:, 0] + 1e-12)
        else:
            rng = np.random.default_rng(0)
            for k in range(5):
                p = np.flatnonzero(core & (L[:, 0] == k))
                if len(p) < 20:
                    p = np.flatnonzero(agree & (L[:, 0] == k))
                if len(p) < 20 and majority_fallback:
                    # Majority fallback: >= 2 masks agree pixel is class k (prevents 1 bad model from erasing real cracks!)
                    cnt_k = (L == k).sum(1)
                    p = np.flatnonzero(cnt_k >= 2)
                if len(p) < 20:
                    continue
                if gmm_k > 1 and len(p) >= 200:
                    sub = p[rng.choice(len(p), min(6000, len(p)), replace=False)] if len(p) > 6000 else p
                    gm = GaussianMixture(n_components=gmm_k, covariance_type="full", reg_covar=1e-3, random_state=0, max_iter=50)
                    gm.fit(F[sub])
                    ll[:, k] = gm.score_samples(F_disp)
                else:
                    Z = F[p]
                    mu = Z.mean(0)
                    C = np.atleast_2d(np.cov(Z.T)) + 1e-3 * np.eye(D)
                    Ci = np.linalg.inv(C)
                    dd = F_disp - mu
                    ll[:, k] = -0.5 * (np.einsum("ij,jk,ik->i", dd, Ci, dd) + np.linalg.slogdet(C)[1])
            lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)

        idx = np.arange(len(L_disp))
        scores = np.array([float(lp[idx, L_disp[:, a]].sum() - lam_bd * proper_border(ms[a])) for a in range(n_masks)])
        if hole_pen > 0:
            scores -= hole_pen * c["holes"]
        if pt_one_piece:
            br_pt = c["l_pt"] > 0.01
            if br_pt.any() and not br_pt.all():
                span = max(float(scores.max() - scores.min()), 1.0)
                scores[br_pt] -= 0.5 * span
        return scores
    return fn


def make_rw(beta=50.0, use_g1=False, norm="p1", lam_bd=0.0):
    def fn(c):
        fd = c["f_p1"] if norm == "p1" else c["f_iqr"]
        feat = (fd["g1"] if use_g1 else fd["im"]).astype(np.float64)
        ms = c["ms"]
        H, W = feat.shape
        L = np.stack(ms, 0)
        agree = (L == L[:1]).all(0)
        disp = ~agree
        n_disp = int(disp.sum())
        if n_disp == 0:
            return np.zeros(len(ms))
        disp_id = np.full((H, W), -1, dtype=np.int32)
        disp_id[disp] = np.arange(n_disp, dtype=np.int32)
        agreed_lab = L[0]
        rows, cols, vals = [], [], []
        rhs = np.zeros((n_disp, 5), dtype=np.float64)
        diag = np.zeros(n_disp, dtype=np.float64)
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
            both = (ui >= 0) & (vi >= 0)
            if both.any():
                ub, vb, wb = ui[both], vi[both], w[both]
                rows.extend([ub, vb]); cols.extend([vb, ub]); vals.extend([-wb, -wb])
                np.add.at(diag, ub, wb); np.add.at(diag, vb, wb)
            u_only = (ui >= 0) & (vi < 0)
            if u_only.any():
                uo, vlo, wo = ui[u_only], v_lab[mask_e][u_only], w[u_only]
                np.add.at(diag, uo, wo); np.add.at(rhs, (uo, vlo), wo)
            v_only = (vi >= 0) & (ui < 0)
            if v_only.any():
                vo, ulo, wo = vi[v_only], u_lab[mask_e][v_only], w[v_only]
                np.add.at(diag, vo, wo); np.add.at(rhs, (vo, ulo), wo)
        rows.append(np.arange(n_disp, dtype=np.int32))
        cols.append(np.arange(n_disp, dtype=np.int32))
        vals.append(diag + 1e-9)
        A = sp.csc_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n_disp, n_disp))
        lu = spla.splu(A)
        probs = np.zeros((n_disp, 5), dtype=np.float64)
        for k in range(5):
            if rhs[:, k].any():
                probs[:, k] = np.clip(lu.solve(rhs[:, k]), 0.0, 1.0)
        probs /= (probs.sum(1, keepdims=True) + 1e-12)
        L_disp = L[:, disp]; idx = np.arange(n_disp)
        return np.array([float(np.log(probs[idx, L_disp[a]] + 1e-4).sum() - lam_bd * proper_border(ms[a])) for a in range(len(ms))])
    return fn


if __name__ == "__main__":
    cases = load_cases("look")
    # Print noise distribution 8-bit vs 16-bit on look!
    n8 = [c["f_p1"]["sigma_n"] for c in cases if c["bits"] == 8]
    n16 = [c["f_p1"]["sigma_n"] for c in cases if c["bits"] == 16]
    print(f"Noise sigma_n (look): 8-bit med={np.median(n8):.4f} (p90={np.percentile(n8,90):.4f}) | 16-bit med={np.median(n16):.4f} (p10={np.percentile(n16,10):.4f})\n", flush=True)

    eval_method("00. Baseline: shipped energy_l1 + 1pc", cases, lambda c: checks.energy(c["img"], c["ms"]), agree_rest=False)
    eval_method("01. Baseline + agree_rest", cases, lambda c: checks.energy(c["img"], c["ms"]), agree_rest=True)
    eval_method("02. Det + no_roll", cases, make_core_energy())
    eval_method("03. Majority-agreed (>=2) fallback", cases, make_core_energy(majority_fallback=True))
    eval_method("04. Pure-core erosion r=3", cases, make_core_energy(erode_r=3))
    eval_method("05. Pure-core erosion r=6", cases, make_core_energy(erode_r=6))
    eval_method("06. Pure-core r=3 + Majority (>=2)", cases, make_core_energy(majority_fallback=True, erode_r=3))
    eval_method("07. Pure-core r=6 + Majority (>=2)", cases, make_core_energy(majority_fallback=True, erode_r=6))
    eval_method("08. Pure-core r=3 + Majority + IQR norm", cases, make_core_energy(norm="iqr", majority_fallback=True, erode_r=3))
    eval_method("09. Pure-core r=6 + Majority + IQR norm", cases, make_core_energy(norm="iqr", majority_fallback=True, erode_r=6))
    eval_method("10. Multimodal GMM (K=2) + Majority + r=3", cases, make_core_energy(majority_fallback=True, erode_r=3, gmm_k=2))
    eval_method("11. Multimodal GMM (K=3) + Majority + r=3", cases, make_core_energy(majority_fallback=True, erode_r=3, gmm_k=3))
    eval_method("12. Appearance k-NN (k=25) + Majority + r=3", cases, make_core_energy(majority_fallback=True, erode_r=3, knn_k=25))
    eval_method("13. Adaptive g1 + Majority + r=3 + IQR", cases, make_core_energy(norm="iqr", majority_fallback=True, erode_r=3, adaptive_g1_thresh=0.12))
    eval_method("14. RandomWalker (beta=20, g1)", cases, make_rw(beta=20.0, use_g1=True))
    eval_method("15. RandomWalker (beta=80, g1)", cases, make_rw(beta=80.0, use_g1=True))
    eval_method("16. RandomWalker (beta=50, raw)", cases, make_rw(beta=50.0, use_g1=False))
    eval_method("17. Pure-core r=3 + Maj + IQR + hole_pen=1", cases, make_core_energy(norm="iqr", majority_fallback=True, erode_r=3, hole_pen=1.0))
    eval_method("18. Pure-core r=3 + Maj + IQR + pt_1pc", cases, make_core_energy(norm="iqr", majority_fallback=True, erode_r=3, pt_one_piece=True))
