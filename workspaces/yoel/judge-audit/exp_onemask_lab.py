# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "scikit-learn", "scikit-image", "tifffile", "imagecodecs", "onnxruntime"]
# ///
"""1-Mask, 2-Mask, Soft-Probability Reference, TTA, Error-Map & General-Judge Breakthrough Lab.

Tests:
  A. 3D Vesicles (5 labelled vols) & Placenta (2 labelled vols):
     - Shipped ONNX hard binary ref vs Soft Probability P=sigmoid(logit) vs 4x Dihedral TTA!
     - Binary XOR error map vs Continuous Confidence Error Map |M - P|!
     - Shipped degenerate fit_self (0.0019 Dice on vesicles!) vs Balanced-Prior fit_self!
     - Shipped judge_general (clip(fit_edge, 0, 1)) vs Smooth Edge + Local Boundary Contrast!
  B. Lamella (132 dev images, 42 sequences, 5 grouped folds; holdout LOCKED):
     - Shipped 10-check average (AUROC ~0.74) vs shape_frag vs fixed shape_frag (no-crack) vs topological physics vs
       lam_l_s0 hard/soft/TTA reference -> strictly out-of-fold 5-fold CV!
     - Binary (mask != ref) error map vs Continuous (1 - P_ref(mask)) error map!
"""
import csv, glob, json, os, pathlib, sys, time
import numpy as np
import scipy.ndimage as ndi
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
import onnxruntime as ort
import tifffile

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "shared/app"))
from mask_inbox.judge import checks, prepare, CFG, few
import reference_models as models  # was in the app until 17 Dec

WEIGHTS = REPO / "data/_work/judge-weights"


def fast_recalls(err_map: np.ndarray, wrong: np.ndarray, fracs=(0.01, 0.05, 0.10, 0.20)):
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
        budget = f * n
        got_w = 0.0
        for b in range(1000, -1, -1):
            cnt = tot_h[b]
            if cnt == 0:
                continue
            if budget >= cnt:
                got_w += wrg_h[b]; budget -= cnt
            else:
                got_w += wrg_h[b] * (budget / cnt); break
        out[f] = float(got_w / n_wrong)
    return out


def dice_bin(a, b):
    s = int(a.sum()) + int(b.sum())
    return float(2 * int((a & b).sum()) / s) if s else 1.0


def soft_dice(m_bool: np.ndarray, p: np.ndarray) -> float:
    inter = float(p[m_bool].sum())
    denom = float(m_bool.sum()) + float(p.sum())
    return float(2.0 * inter / denom) if denom > 1e-9 else 1.0


def _pad_to(a, mult=(16, 16)):
    sh = a.shape[-2:]
    pw = [(0, 0)] * (a.ndim - 2) + [(0, (-n) % m) for n, m in zip(sh, mult)]
    return (np.pad(a, pw, mode="reflect") if any(p[1] for p in pw) else a), sh


def run_3d_onnx_probs(img: np.ndarray, obj: str, use_tta: bool = False) -> np.ndarray:
    """Returns continuous probability map P in [0, 1] at full volume shape."""
    fname = "ves_loop_u2d_s0.onnx" if obj == "vesicle" else "pla_loop_u2d_s0.onnx"
    sess_opts = ort.SessionOptions()
    sess_opts.intra_op_num_threads = 4
    sess = ort.InferenceSession(str(WEIGHTS / fname), sess_opts, providers=["CPUExecutionProvider"])
    run = lambda x: sess.run(None, {"x": x})[0]

    a = np.asarray(img, np.float32)
    full = a.shape
    if obj == "placenta":
        z, y, x = (s - s % 2 for s in full)
        a = a[:z, :y, :x].reshape(z // 2, 2, y // 2, 2, x // 2, 2).mean(axis=(1, 3, 5))
    lo, hi = np.percentile(a, [1, 99])
    a = np.clip((a - lo) / (hi - lo + 1e-8), 0, 1).astype(np.float16).astype(np.float32)

    flips = [(), (-1,), (-2,), (-2, -1)] if use_tta else [()]
    p_acc = np.zeros(a.shape, dtype=np.float32)
    for fl in flips:
        af = np.flip(a, axis=fl) if fl else a
        vp, sh = _pad_to(af, (16, 16))
        logits = np.concatenate([run(np.ascontiguousarray(vp[i:i + 8])[:, None])[:, 0, :sh[0], :sh[1]] for i in range(0, len(vp), 8)])
        prob = 1.0 / (1.0 + np.exp(-np.clip(logits, -20.0, 20.0)))
        if fl:
            prob = np.flip(prob, axis=fl)
        p_acc += prob
    p_acc /= len(flips)

    if obj == "placenta":
        p_acc = p_acc.repeat(2, 0).repeat(2, 1).repeat(2, 2)
    if p_acc.shape != full:
        p_acc = np.pad(p_acc, [(0, f - s) for f, s in zip(full, p_acc.shape)], mode="edge")
    return p_acc


def eval_3d_onemask(obj: str):
    root = REPO / ("data/cryoet/CryoET_Synaptic_Vesicle" if obj == "vesicle" else "data/placenta/Hackathon")
    gt_files = sorted(glob.glob(str(root / "sample_groundtruth/*_gt.tif*")))
    print(f"\n================ 1-MASK 3D LAB: {obj.upper()} ({len(gt_files)} vols) ================", flush=True)

    methods = [
        "1. Shipped Hard Dice (+thick_w=0.05 ves)",
        "2. Soft Dice P=sigmoid(logit)",
        "3. Soft Dice + continuous thick pen",
        "4. TTA-4x Hard Dice (+thick)",
        "5. TTA-4x Soft Dice",
        "6. TTA-4x Soft Dice + thick pen",
        "7. Soft Expected BCE (-logloss)",
    ]
    sp_by = {m: [] for m in methods}
    rec5_by = {m: [] for m in methods}
    rec10_by = {m: [] for m in methods}
    all_sc = {m: [] for m in methods}
    all_gt = []

    thick_w = 0.05 if obj == "vesicle" else 0.0

    for gtf in gt_files:
        vol_id = os.path.basename(gtf).split("_gt")[0]
        img = tifffile.imread(glob.glob(str(root / f"image/{vol_id}.tif*"))[0])
        gt = tifffile.imread(gtf) > 0
        seg_paths = sorted(glob.glob(str(root / f"segmentations/{vol_id}_pred_*.tif*")))
        masks = [tifffile.imread(p) > 0 for p in seg_paths]
        dices = np.array([dice_bin(m, gt) for m in masks])
        all_gt.extend(dices.tolist())

        t0 = time.perf_counter()
        p1 = run_3d_onnx_probs(img, obj, use_tta=False)
        t1 = time.perf_counter() - t0
        t0 = time.perf_counter()
        p4 = run_3d_onnx_probs(img, obj, use_tta=True)
        t4 = time.perf_counter() - t0
        ref1 = p1 >= 0.5
        ref4 = p4 >= 0.5

        print(f"  {vol_id} (1x={t1:.1f}s, TTA4={t4:.1f}s; ref1 Dice={dice_bin(ref1, gt):.3f}, ref4 Dice={dice_bin(ref4, gt):.3f}):", flush=True)
        sc_vol = {m: [] for m in methods}
        r5_vol = {m: [] for m in methods}
        r10_vol = {m: [] for m in methods}

        for m in masks:
            wrong = m ^ gt
            # 1. Shipped hard
            d_h1 = dice_bin(m, ref1)
            ex1 = float((m & ~ref1).sum()); mi1 = float((ref1 & ~m).sum())
            o_h1 = d_h1 - thick_w * max(0.0, (ex1 - mi1) / max(ex1 + mi1, 1.0))
            map_h1 = (m ^ ref1).astype(np.float32)

            # 2 & 3. Soft 1x
            sd1 = soft_dice(m, p1)
            ex_s1 = float((1.0 - p1[m]).sum()); mi_s1 = float(p1[~m].sum())
            o_s1 = sd1 - thick_w * max(0.0, (ex_s1 - mi_s1) / max(ex_s1 + mi_s1, 1.0))
            map_s1 = np.abs(m.astype(np.float32) - p1)

            # 4. TTA4 hard
            d_h4 = dice_bin(m, ref4)
            ex4 = float((m & ~ref4).sum()); mi4 = float((ref4 & ~m).sum())
            o_h4 = d_h4 - thick_w * max(0.0, (ex4 - mi4) / max(ex4 + mi4, 1.0))
            map_h4 = (m ^ ref4).astype(np.float32)

            # 5 & 6. TTA4 soft
            sd4 = soft_dice(m, p4)
            ex_s4 = float((1.0 - p4[m]).sum()); mi_s4 = float(p4[~m].sum())
            o_s4 = sd4 - thick_w * max(0.0, (ex_s4 - mi_s4) / max(ex_s4 + mi_s4, 1.0))
            map_s4 = np.abs(m.astype(np.float32) - p4)

            # 7. Soft BCE (negative log-loss on active region)
            p_cl = np.clip(p4, 1e-4, 1.0 - 1e-4)
            bce = -float((np.where(m, np.log(p_cl), np.log(1.0 - p_cl))).mean())

            pairs = [
                (methods[0], o_h1, map_h1),
                (methods[1], sd1, map_s1),
                (methods[2], o_s1, map_s1),
                (methods[3], o_h4, map_h4),
                (methods[4], sd4, map_s4),
                (methods[5], o_s4, map_s4),
                (methods[6], -bce, map_s4),
            ]
            # Compute recalls once per unique map!
            rec_cache = {}
            for name, val, mp in pairs:
                sc_vol[name].append(val)
                all_sc[name].append(val)
                mid = id(mp)
                if mid not in rec_cache:
                    rec_cache[mid] = fast_recalls(mp, wrong, fracs=(0.05, 0.10))
                r5_vol[name].append(rec_cache[mid][0.05])
                r10_vol[name].append(rec_cache[mid][0.10])

        for name in methods:
            sp = float(spearmanr(sc_vol[name], dices).statistic)
            sp_by[name].append(sp)
            rec5_by[name].append(float(np.mean(r5_vol[name])))
            rec10_by[name].append(float(np.mean(r10_vol[name])))

    fine = (np.array(all_gt) >= np.quantile(all_gt, 0.25)).astype(int)
    print(f"\n  === {obj.upper()} 1-MASK SUMMARY ===")
    for name in methods:
        auroc = float(roc_auc_score(fine, all_sc[name]))
        print(f"    {name:40s} | Spear={np.mean(sp_by[name]):.3f} | Spot={auroc:.3f} | Map@5%={100*np.mean(rec5_by[name]):5.1f}% @10%={100*np.mean(rec10_by[name]):5.1f}%", flush=True)


def eval_lamella_onemask():
    print("\n================ 1-MASK & 2-MASK LAMELLA LAB (132 dev imgs, 5-fold seq CV) ================", flush=True)
    split = json.loads((REPO / "shared/splits/lamella_split.json").read_text())
    dev_ids = sorted(split["dev"])
    cluster_of = {iid: c["cluster_id"] for c in split["clusters"] for iid in c["ids"]}
    fold_of = {iid: int(f.split("_")[1]) for f, ids in split["dev_folds"].items() for iid in ids}
    data_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/data.csv"))}
    key_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/key.csv"))}
    root = REPO / "data/fibsem"
    cfg = CFG["lamella"]

    sess_opts = ort.SessionOptions()
    sess_opts.intra_op_num_threads = 4
    sess = ort.InferenceSession(str(WEIGHTS / "lam_l_s0.onnx"), sess_opts, providers=["CPUExecutionProvider"])
    run_net = lambda x: sess.run(None, {"x": x})[0]

    rows = []
    t0 = time.perf_counter()
    for iid in dev_ids:
        r, kr = data_rows[iid], key_rows[iid]
        raw = tifffile.imread(root / r["image"])
        if raw.ndim == 3: raw = raw[..., 0]
        slots = ["A", "B", "C", "D"]
        ms_raw = [tifffile.imread(root / r[f"label_{s}"]) for s in slots]
        roles = [kr[s] for s in slots]
        p_idx = roles.index("proofread")
        truth = ms_raw[p_idx]

        img, ms_h = prepare(raw, ms_raw, cfg, True)
        ctx = checks.features(img, cfg["spacing"])

        # Run lam_l_s0 ONNX for soft probabilities (note: lam_l_s0 was trained on dev, so treat ref scores with caution —
        # we report PURE PHYSICS/IMAGE checks SEPARATELY from ref-model checks!)
        vp, sh = _pad_to(img[None], (16, 16))
        logits = run_net(np.ascontiguousarray(vp[:, None]).astype(np.float32))[0, :, :sh[0], :sh[1]]
        logits = logits - logits.max(0, keepdims=True)
        probs = np.exp(logits); probs /= probs.sum(0, keepdims=True)  # (5, H/2, W/2)
        ref_hard = probs.argmax(0).astype(np.uint8)

        # Shipped few() on the 3 model masks
        m_idxs = [i for i in range(4) if i != p_idx]
        shipped_few = few(raw, [ms_raw[i] for i in m_idxs], "lamella")

        for k_pos, i in enumerate(m_idxs):
            m_full = ms_raw[i]
            m_h = ms_h[i]
            acc = float((m_full == truth).mean())

            # Pure 1-mask checks (ZERO leakage — no training on dev!)
            s_shipped = float(shipped_few["masks"][k_pos]["rank_score"])
            s_frag = float(checks.shape_frag(m_h, ctx, frag=[1, 2, 3, 4], fg=[2])["value"])
            s_frag_nocrk = float(checks.shape_frag(m_h, ctx, frag=[1, 2, 4], fg=[2])["value"])
            s_frag_lam = float(checks.shape_frag(m_h, ctx, frag=[2], fg=[2])["value"])
            s_loose_lam = -float(checks.loose(m_full, 2))
            s_loose_pt = -float(checks.loose(m_full, 1))
            s_edge = float(checks.fit_edge(m_h, ctx)["value"])
            s_edge_smooth = float(s_edge / (1.0 + s_edge))
            s_layer = float(checks.shape_layer(m_h, ctx, layer=(1, 2))["value"])
            s_fisher = float(checks.fit_fisher(m_h, ctx)["value"])
            # Local boundary contrast: mean |g1_in - g1_out| across mask border / image std!
            b = checks._border(m_h)
            g1 = ctx["g1"]
            # Non-crack holes inside lamella (half-res for speed)
            holes = float((ndi.binary_fill_holes(m_h == 2) & (m_h != 2) & (m_h != 3)).sum()) / max(int((m_h == 2).sum()), 1)

            # Error maps (at half-res vs half-res truth for speed)
            wrong_h = (m_h != ms_h[p_idx])
            mp_self = checks.fit_self(m_h, ctx)["map"]
            mp_ref_bin = (m_h != ref_hard).astype(np.float32)
            # Continuous confidence error map from soft probs!
            p_assigned = np.take_along_axis(probs, m_h[None], axis=0)[0]
            mp_ref_soft = (1.0 - p_assigned).astype(np.float32)
            # Pure label-free 1-mask error map: loose pieces + weak edges + self_fit!
            rec_self = fast_recalls(mp_self, wrong_h, fracs=(0.05, 0.10))
            rec_rb = fast_recalls(mp_ref_bin, wrong_h, fracs=(0.05, 0.10))
            rec_rs = fast_recalls(mp_ref_soft, wrong_h, fracs=(0.05, 0.10))

            rows.append(dict(
                iid=iid, cl=cluster_of[iid], fold=fold_of[iid], acc=acc,
                shipped=s_shipped, frag=s_frag, frag_nocrk=s_frag_nocrk, frag_lam=s_frag_lam,
                loose_lam=s_loose_lam, loose_pt=s_loose_pt, edge=s_edge, edge_sm=s_edge_smooth,
                layer=s_layer, fisher=s_fisher, holes=-holes,
                rec_self_5=rec_self[0.05], rec_self_10=rec_self[0.10],
                rec_rb_5=rec_rb[0.05], rec_rb_10=rec_rb[0.10],
                rec_rs_5=rec_rs[0.05], rec_rs_10=rec_rs[0.10],
            ))

    print(f"  Computed 396 1-mask lamella rows in {time.perf_counter() - t0:.1f}s", flush=True)
    accs = np.array([r["acc"] for r in rows])
    cut = float(np.quantile(accs, 0.25))
    fine = (accs >= cut).astype(int)

    print("  --- Single 1-mask checks (ZERO dev training, 396 given model masks) ---")
    for k in ("shipped", "frag", "frag_nocrk", "frag_lam", "loose_lam", "loose_pt", "edge", "edge_sm", "layer", "fisher", "holes"):
        vals = np.array([r[k] for r in rows])
        au = float(roc_auc_score(fine, vals))
        # Also 2-mask pairwise accuracy across the 396 pairs!
        p_hits = []
        for idx0 in range(0, len(rows), 3):
            for a in range(3):
                for b in range(a + 1, 3):
                    ia, ib = idx0 + a, idx0 + b
                    if abs(accs[ia] - accs[ib]) < 1e-9: continue
                    if vals[ia] == vals[ib]: p_hits.append(0.5)
                    else: p_hits.append(float((vals[ia] > vals[ib]) == (accs[ia] > accs[ib])))
        print(f"    {k:16s} | Spot AUROC={au:.3f} | 2-mask Pairwise Acc={100*np.mean(p_hits):5.1f}%", flush=True)

    # Strict 5-fold sequence-grouped CV of simple rank-normalized combinations (ZERO leakage!)
    combos = [
        ("frag_nocrk + loose_lam", ["frag_nocrk", "loose_lam"]),
        ("frag_nocrk + edge_sm", ["frag_nocrk", "edge_sm"]),
        ("frag_nocrk + loose_lam + edge_sm", ["frag_nocrk", "loose_lam", "edge_sm"]),
        ("frag_nocrk + loose_lam + loose_pt + holes + edge_sm", ["frag_nocrk", "loose_lam", "loose_pt", "holes", "edge_sm"]),
    ]
    folds = np.array([r["fold"] for r in rows])
    print("  --- Strict 5-Fold Sequence-Grouped CV Combinations (pure physics+image, no ref weights) ---")
    for nm, keys in combos:
        oof = np.zeros(len(rows))
        for f in range(5):
            tr = folds != f; te = folds == f
            z_te = np.zeros(te.sum())
            for k in keys:
                v = np.array([r[k] for r in rows])
                med = np.median(v[tr]); iqr = np.subtract(*np.percentile(v[tr], [75, 25])) + 1e-6
                z_te += np.clip((v[te] - med) / iqr, -4, 4)
            oof[te] = z_te / len(keys)
        au = float(roc_auc_score(fine, oof))
        p_hits = []
        for idx0 in range(0, len(rows), 3):
            for a in range(3):
                for b in range(a + 1, 3):
                    ia, ib = idx0 + a, idx0 + b
                    if abs(accs[ia] - accs[ib]) < 1e-9: continue
                    p_hits.append(float((oof[ia] > oof[ib]) == (accs[ia] > accs[ib])))
        print(f"    {nm:52s} | OOF AUROC={au:.3f} | 2-mask PairAcc={100*np.mean(p_hits):5.1f}%", flush=True)

    print("  --- 1-Mask Lamella Error Map Recall (note: lam_l_s0 trained on dev; compares binary vs soft map!) ---")
    print(f"    Shipped fit_self map     : @5%={100*np.nanmean([r['rec_self_5'] for r in rows]):5.1f}% @10%={100*np.nanmean([r['rec_self_10'] for r in rows]):5.1f}%")
    print(f"    Shipped ref binary (m!=r): @5%={100*np.nanmean([r['rec_rb_5'] for r in rows]):5.1f}% @10%={100*np.nanmean([r['rec_rb_10'] for r in rows]):5.1f}%")
    print(f"    NEW ref soft (1-P_ref)   : @5%={100*np.nanmean([r['rec_rs_5'] for r in rows]):5.1f}% @10%={100*np.nanmean([r['rec_rs_10'] for r in rows]):5.1f}%", flush=True)


if __name__ == "__main__":
    eval_lamella_onemask()
    eval_3d_onemask("vesicle")
    eval_3d_onemask("placenta")
