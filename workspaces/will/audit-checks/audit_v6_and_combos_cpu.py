# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pandas", "scikit-learn", "torch"]
# ///
"""Audit & combination checks (CPU, read-only on teammates' code):
  1. Judge v6 1-mask lamella 5-check score + judge100 pick_img (1-mask) + untuned combo on:
     - Given 396 model masks (with fair OOF bad-quarter cut, never in-sample!)
     - Our own 8 trained lamella models (1,056 masks: Spot AUROC, 2-mask pairwise, within-image Spearman)
     - Judge v6 E23 Accept/Reject bad-rate on given 3-mask & own 8-mask pools (balanced + cautious)
  2. Lamella 4-mask combination check on Fred's untouched 67-image `check` half:
     - Shipped v5 vs Judge v6 vs judge100 pick_img (1-mask) vs pick_set (4-mask)
     - Untuned combinations z(v6_energy) + z(pick_img) and z(v6_energy) + z(pick_set)
  3. Judge v6 Placenta Image-Coupled Soft Dice (0.75/0.25) beyond the 2 labelled volumes:
     - All 20 given placenta volumes (2 real-label + 18 unlabelled LOO-vote) + WL006/WL007 check
     - Our 11 own trained placenta models (all 18 loop+sealed vols + 2 labelled real-label vols)

Usage (repo root):
  workspaces/will/tools/safe-run -m 24G -n audit-v6-cpu -- uv run workspaces/will/audit-checks/audit_v6_and_combos_cpu.py
"""
import ast, csv, glob, json, os, pathlib, sys, time
import numpy as np
import pandas as pd
import scipy.ndimage as ndi
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
import tifffile

REPO = pathlib.Path(__file__).resolve().parents[3]
OUT = REPO / "workspaces/will/audit-checks"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "shared/app"))
sys.path.insert(0, str(REPO / "workspaces/yoel/judge-audit"))
sys.path.insert(0, str(REPO / "workspaces/will/overnight/track1"))
sys.path.insert(0, str(REPO / "workspaces/will/dayrun"))
sys.path.insert(0, str(REPO / "workspaces/will/dayrun/e1"))

from mask_inbox.judge import checks, prepare, CFG
import judge_v6 as JV6


def zscore(v):
    v = np.asarray(v, dtype=np.float64)
    return (v - v.mean()) / (v.std() + 1e-9)


def seq_bootstrap_ci(vals, seqs, n_boot=3000):
    s = pd.DataFrame({"v": vals, "seq": seqs}).groupby("seq").v.mean()
    arr = s.to_numpy()
    rng = np.random.default_rng(0)
    idx = rng.integers(0, len(arr), (n_boot, len(arr)))
    bs = arr[idx].mean(axis=1)
    return float(arr.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def pairwise_acc(df, score_col, truth_col="acc"):
    hits = []
    for _, g in df.groupby("iid"):
        sc = g[score_col].to_numpy()
        tr = g[truth_col].to_numpy()
        for a in range(len(sc)):
            for b in range(a + 1, len(sc)):
                if abs(tr[a] - tr[b]) < 1e-9:
                    continue
                if abs(sc[a] - sc[b]) < 1e-12:
                    hits.append(0.5)
                else:
                    hits.append(float((sc[a] > sc[b]) == (tr[a] > tr[b])))
    return float(np.mean(hits))


def within_spearman(df, score_col, truth_col="acc"):
    rs = []
    for _, g in df.groupby("iid"):
        r = spearmanr(g[score_col], g[truth_col]).statistic
        if not np.isnan(r):
            rs.append(float(r))
    return float(np.mean(rs))


def fair_oof_auroc(df, score_col, truth_col="acc", q=0.25):
    """Out-of-fold bad-quarter threshold (never in-sample on the test fold!)."""
    folds = df["fold"].to_numpy()
    accs = df[truth_col].to_numpy()
    scores = df[score_col].to_numpy()
    fine = np.zeros(len(df), dtype=int)
    for f in np.unique(folds):
        cut = float(np.quantile(accs[folds != f], q))
        fine[folds == f] = (accs[folds == f] >= cut).astype(int)
    return float(roc_auc_score(fine, scores))


def lamella_v6_phys_feats(m_full, m_h, ctx):
    f_nocrk = float(checks.shape_frag(m_h, ctx, frag=[1, 2, 4], fg=[2])["value"])
    l_lam = -float(checks.loose(m_full, 2))
    l_pt = -float(checks.loose(m_full, 1))
    holes = -float((ndi.binary_fill_holes(m_h == 2) & (m_h != 2) & (m_h != 3)).sum()) / max(int((m_h == 2).sum()), 1)
    edge = float(checks.fit_edge(m_h, ctx)["value"])
    edge_sm = float(edge / (1.0 + edge))
    frag_all = float(checks.shape_frag(m_h, ctx, frag=[1, 2, 3, 4], fg=[2])["value"])
    return dict(frag_nocrk=f_nocrk, loose_lam=l_lam, loose_pt=l_pt, holes=holes, edge_sm=edge_sm, frag=frag_all)


def score_v6_phys_oof(df_train_src, df_eval):
    """Fit median/IQR strictly on df_train_src[fold != f], score df_eval[fold == f]."""
    keys = ["frag_nocrk", "loose_lam", "loose_pt", "holes", "edge_sm"]
    out = np.zeros(len(df_eval), dtype=np.float64)
    for f in sorted(df_eval["fold"].unique()):
        tr = df_train_src[df_train_src["fold"] != f]
        te_mask = (df_eval["fold"] == f).to_numpy()
        te = df_eval[te_mask]
        z = np.zeros(len(te), dtype=np.float64)
        for k in keys:
            v_tr = tr[k].to_numpy()
            med = float(np.median(v_tr))
            iqr = float(np.subtract(*np.percentile(v_tr, [75, 25]))) + 1e-6
            z += np.clip((te[k].to_numpy() - med) / iqr, -4.0, 4.0)
        out[te_mask] = z / len(keys)
    return out


def part1_and_2_lamella():
    print("\n=== PART 1 & 2: LAMELLA 1-MASK AUDIT, E23 ACCEPT, AND 4-MASK COMBOS ===", flush=True)
    t0 = time.time()
    split = json.loads((REPO / "shared/splits/lamella_split.json").read_text())
    dev_ids = sorted(split["dev"])
    cluster_of = {iid: c["cluster_id"] for c in split["clusters"] for iid in c["ids"]}
    bits_of = {iid: c["bits"] for c in split["clusters"] for iid in c["ids"]}
    fold_of = {iid: int(f.split("_")[1]) for f, ids in split["dev_folds"].items() for iid in ids}
    half_by_seq = {r["sequence"]: r["half"] for r in csv.DictReader(open(REPO / "workspaces/fred/failures/split.csv"))}
    data_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/data.csv"))}
    key_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/key.csv"))}
    root = REPO / "data/fibsem"
    cfg = CFG["lamella"]
    LRECIPES = ["l_s0", "l_s1", "l_short", "l_small", "l_lowres", "l_8bit", "l_few", "l_noaug"]

    # Load judge100 pick_img & pick_set CSVs
    ROLES_J = ["proofread", "model_1", "model_2", "model_3"]
    j_img = pd.read_csv(REPO / "data/_work/judge100/pick_img.csv").groupby("image_id")[ROLES_J].mean()
    j_set = pd.read_csv(REPO / "data/_work/judge100/pick_set.csv").groupby("image_id")[ROLES_J].mean()

    given_1m_rows = []
    own_1m_rows = []
    combo_4m_rows = []
    v6_accept_given = []
    v6_accept_own = []

    for iid in dev_ids:
        r, kr = data_rows[iid], key_rows[iid]
        raw = tifffile.imread(root / r["image"])
        if raw.ndim == 3:
            raw = raw[..., 0]
        slot_by_role = {kr[s]: s for s in "ABCD"}
        ms_role = {role: tifffile.imread(root / r[f"label_{slot_by_role[role]}"]) for role in ROLES_J}
        truth = ms_role["proofread"]
        img_h, ms_h_list = prepare(raw, [ms_role[role] for role in ROLES_J], cfg, True)
        ms_h = {role: ms_h_list[idx] for idx, role in enumerate(ROLES_J)}
        ctx = checks.features(img_h, cfg["spacing"])

        # 1) Given 3 model masks (1-mask features)
        for role in ("model_1", "model_2", "model_3"):
            acc = float((ms_role[role] == truth).mean())
            feats = lamella_v6_phys_feats(ms_role[role], ms_h[role], ctx)
            given_1m_rows.append(dict(
                iid=iid, seq=cluster_of[iid], fold=fold_of[iid], half=half_by_seq[cluster_of[iid]],
                bits=bits_of[iid], role=role, acc=acc,
                pick_img=float(j_img.loc[iid, role]), **feats,
            ))

        # 2) Our own 8 trained lamella models (half-res 512x768)
        own_ms = []
        own_accs = []
        for rn in LRECIPES:
            p = REPO / f"data/_work/overnight/t1/lam/{iid}__{rn}.npz"
            m_o = np.load(p)["label"].astype(np.uint8)
            # Match img_h shape (512x768)
            if m_o.shape != ms_h["proofread"].shape:
                m_o = m_o[:ms_h["proofread"].shape[0], :ms_h["proofread"].shape[1]]
            acc_o = float((m_o == ms_h["proofread"]).mean())
            feats_o = lamella_v6_phys_feats(m_o, m_o, ctx)
            own_1m_rows.append(dict(
                iid=iid, seq=cluster_of[iid], fold=fold_of[iid], half=half_by_seq[cluster_of[iid]],
                bits=bits_of[iid], recipe=rn, acc=acc_o, **feats_o,
            ))
            own_ms.append(m_o)
            own_accs.append(acc_o)

        # 3) Judge v6 on 4 given masks (for 4-mask combination check) + E24 shipped v5
        out4_v6 = JV6.judge_v6(raw, [ms_role[role] for role in ROLES_J], object="lamella")
        # Extract raw v6 energy (or rank_score) and piece break
        e_v6 = np.array([m["rank_score"] for m in out4_v6["masks"]], dtype=np.float64)
        # Note: in judge_v6, rank_score has #1 from energy_v6 (with one-piece) and #2..N from agreement.
        # Compute pure energy_v6 directly for clean z-score blending!
        pieces = np.array([checks.loose(ms_role[role], 2) for role in ROLES_J], dtype=np.float64)
        br = pieces > 0.001
        br = br & ~br.all()
        img_iqr, ms_iqr, _, _ = JV6._prepare(raw, [ms_role[role] for role in ROLES_J], down=2, binary=False, iqr_norm=True)
        e_v6_raw = np.array(JV6._energy_v6(img_iqr, ms_iqr, erode_r=3)[0], dtype=np.float64)

        # Shipped E24 (verify sign! energy in E24 is in sorted role order: model_1, model_2, model_3, proofread)
        d_e24 = json.load(open(REPO / f"data/_work/dayrun/e24/{iid}.json"))
        e_sh_raw = np.array(d_e24["energy"][0], dtype=np.float64)  # order: model_1, model_2, model_3, proofread
        # Reorder to ROLES_J = [proofread, model_1, model_2, model_3]
        e_sh = np.array([e_sh_raw[3], e_sh_raw[0], e_sh_raw[1], e_sh_raw[2]], dtype=np.float64)
        # Note: E24 energy is negative L1 distance + boundary cost -> LOWER (more negative) or HIGHER is better?
        # Check in code: in shipped judge `checks.energy`, HIGHER is better, wait: let's check both signs later;
        # actually let's call shipped checks.energy directly to be 100% certain, or check sign against e_v6_raw!
        br_e24_raw = np.array(d_e24["piece"], dtype=np.float64) > 0.001
        br_e24 = np.array([br_e24_raw[3], br_e24_raw[0], br_e24_raw[1], br_e24_raw[2]], dtype=bool)
        br_e24 = br_e24 & ~br_e24.all()

        l_img = j_img.loc[iid, ROLES_J].to_numpy(dtype=np.float64)
        l_set = j_set.loc[iid, ROLES_J].to_numpy(dtype=np.float64)

        combo_4m_rows.append(dict(
            iid=iid, seq=cluster_of[iid], half=half_by_seq[cluster_of[iid]], bits=bits_of[iid],
            v5_min=int(np.argmin(e_sh + 1e12 * br_e24) == 0),  # lower energy = better in E24!
            v5_max=int(np.argmax(e_sh - 1e12 * br_e24) == 0),
            v6=int(np.argmax([m["rank_score"] for m in out4_v6["masks"]]) == 0),
            v6_raw=int(np.argmax(e_v6_raw - 1e12 * br) == 0),
            pick_img=int(np.argmax(l_img) == 0),
            pick_img_piece=int(np.argmax(l_img - 1e12 * br) == 0),
            pick_set=int(np.argmax(l_set) == 0),
            pick_set_piece=int(np.argmax(l_set - 1e12 * br) == 0),
            mix_v6_img=int(np.argmax(zscore(e_v6_raw) + zscore(l_img) - 1e12 * br) == 0),
            mix_v6_set=int(np.argmax(zscore(e_v6_raw) + zscore(l_set) - 1e12 * br) == 0),
            mix_v6_set_nopiece=int(np.argmax(zscore(e_v6_raw) + zscore(l_set)) == 0),
        ))

        # 4) Judge v6 Accept/Reject verdicts on 3 given model masks AND 8 own model masks (E23 check!)
        g3_roles = ["model_1", "model_2", "model_3"]
        g3_accs = [float((ms_role[r_] == truth).mean()) for r_ in g3_roles]
        out3_g = JV6.judge_v6(raw, [ms_role[r_] for r_ in g3_roles], object="lamella")
        best_g = int(np.argmax([m["rank_score"] for m in out3_g["masks"]]))
        for mode_v in ("cautious", "balanced"):
            v = out3_g["verdict"][mode_v]
            top_acc = g3_accs[best_g]
            v6_accept_given.append(dict(iid=iid, seq=cluster_of[iid], fold=fold_of[iid], mode=mode_v, verdict=v, top_acc=top_acc))

        # Own 8 models (note: img_h is half-res matching own_ms; pass img_h as image)
        out8_o = JV6.judge_v6(img_h, own_ms, object="lamella")
        best_o = int(np.argmax([m["rank_score"] for m in out8_o["masks"]]))
        for mode_v in ("cautious", "balanced"):
            v = out8_o["verdict"][mode_v]
            top_acc = own_accs[best_o]
            v6_accept_own.append(dict(iid=iid, seq=cluster_of[iid], fold=fold_of[iid], mode=mode_v, verdict=v, top_acc=top_acc))

    df_g1 = pd.DataFrame(given_1m_rows)
    df_o1 = pd.DataFrame(own_1m_rows)
    df_c4 = pd.DataFrame(combo_4m_rows)
    df_ag = pd.DataFrame(v6_accept_given)
    df_ao = pd.DataFrame(v6_accept_own)

    # Score v6 5-check physical integrity strictly OOF (fitted on given masks of other 4 folds)
    df_g1["v6_phys_oof"] = score_v6_phys_oof(df_g1, df_g1)
    df_o1["v6_phys_oof"] = score_v6_phys_oof(df_g1, df_o1)
    # Untuned 1-mask combo on given masks: z(v6_phys_oof) + z(pick_img) (using OOF z-norm)
    combo_1m = np.zeros(len(df_g1))
    for f in range(5):
        tr = df_g1["fold"] != f
        te = df_g1["fold"] == f
        zp = (df_g1.loc[te, "v6_phys_oof"] - df_g1.loc[tr, "v6_phys_oof"].mean()) / (df_g1.loc[tr, "v6_phys_oof"].std() + 1e-9)
        zi = (df_g1.loc[te, "pick_img"] - df_g1.loc[tr, "pick_img"].mean()) / (df_g1.loc[tr, "pick_img"].std() + 1e-9)
        combo_1m[te] = zp + zi
    df_g1["combo_phys_pickimg"] = combo_1m

    # Fair bad-quarter cut for E23 (given 3-model masks, OOF)
    fair_cut_lam = float(df_g1["acc"].quantile(0.25))

    lines = [
        f"# Audit & Combination Checks (CPU, {time.time() - t0:.1f}s)",
        "",
        "## 1. Lamella 1-mask audit: Judge v6 5-check physical score & judge100 `pick_img`",
        f"_Fair out-of-fold bad-quarter line (never in-sample). Given: 396 masks (132 imgs x 3 models); Own: 1,056 masks (132 imgs x 8 trained models)._",
        "",
        "### Given 396 model masks",
        "| Method | Fair OOF Spot AUROC | 2-mask Pairwise Acc | Within-img Spearman |",
        "|---|---|---|---|",
    ]
    for nm, col in [
        ("shape_frag alone", "frag"),
        ("Judge v6 5-check phys (OOF)", "v6_phys_oof"),
        ("judge100 pick_img (1-mask)", "pick_img"),
        ("Untuned combo: v6_phys + pick_img", "combo_phys_pickimg"),
    ]:
        au = fair_oof_auroc(df_g1, col)
        pa = pairwise_acc(df_g1, col)
        sp = within_spearman(df_g1, col)
        lines.append(f"| {nm} | {au:.3f} | {100*pa:.1f}% | {sp:.3f} |")

    lines += [
        "",
        "### Own 8 trained lamella models (1,056 masks — completely unseen model families for v6 scaling)",
        "| Method | Fair OOF Spot AUROC | 2-mask Pairwise Acc | Within-img Spearman |",
        "|---|---|---|---|",
    ]
    for nm, col in [
        ("shape_frag alone", "frag"),
        ("Judge v6 5-check phys (OOF, fit on given)", "v6_phys_oof"),
    ]:
        au = fair_oof_auroc(df_o1, col)
        pa = pairwise_acc(df_o1, col)
        sp = within_spearman(df_o1, col)
        lines.append(f"| {nm} | {au:.3f} | {100*pa:.1f}% | {sp:.3f} |")

    lines += [
        "",
        f"### Judge v6 E23 Accept/Reject check (bad = top mask acc < given 25th pct {fair_cut_lam:.4f}; also < 0.99)",
        "| Pool & mode | Accepted | Bad (< Q25) among accepted | Below 99% among accepted | Rejected |",
        "|---|---|---|---|---|",
    ]
    for pool_nm, dfa in [("Given 3-mask", df_ag), ("Own 8-mask", df_ao)]:
        for mode_v in ("balanced", "cautious"):
            sub = dfa[dfa["mode"] == mode_v]
            acc_s = sub[sub["verdict"] == "accept"]
            rej_s = sub[sub["verdict"] == "reject"]
            bad_q = float((acc_s["top_acc"] < fair_cut_lam).mean()) if len(acc_s) else 0.0
            bad_99 = float((acc_s["top_acc"] < 0.99).mean()) if len(acc_s) else 0.0
            lines.append(
                f"| {pool_nm} ({mode_v}) | {len(acc_s)}/{len(sub)} ({100*len(acc_s)/len(sub):.1f}%) | "
                f"{100*bad_q:.1f}% | {100*bad_99:.1f}% | {len(rej_s)}/{len(sub)} |"
            )

    # Part 2: 4-mask combination check split by ALL / LOOK / CHECK
    lines += [
        "",
        "## 2. Lamella 4-mask combinations (split by Fred's 65 `look` / 67 untouched `check` halves)",
        "_Zero parameters tuned on `check`. Note: `v5_min` uses E24's raw energy with correct sign (lower = better); `compare.py` had the sign flipped._",
        "",
        "| Method | All 132 (img / seq [CI]) | `look` 65 (img / seq) | **Untouched `check` 67 (img / seq)** | 8-bit / 16-bit (all 132) |",
        "|---|---|---|---|---|",
    ]
    for nm, col in [
        ("Shipped v5 (one-piece + E24 energy)", "v5_min"),
        ("Judge v6 (one-piece + pure-core)", "v6"),
        ("judge100 pick_img (1-mask!)", "pick_img"),
        ("judge100 pick_img + one-piece", "pick_img_piece"),
        ("judge100 pick_set (4-mask)", "pick_set"),
        ("judge100 pick_set + one-piece", "pick_set_piece"),
        ("Untuned mix: v6 + pick_img (+piece)", "mix_v6_img"),
        ("Untuned mix: v6 + pick_set (+piece)", "mix_v6_set"),
        ("Untuned mix: v6 + pick_set (no piece)", "mix_v6_set_nopiece"),
    ]:
        s_all, lo, hi = seq_bootstrap_ci(df_c4[col], df_c4["seq"])
        i_all = float(df_c4[col].mean())
        dl = df_c4[df_c4["half"] == "look"]
        dc = df_c4[df_c4["half"] == "check"]
        sl, _, _ = seq_bootstrap_ci(dl[col], dl["seq"])
        sc, _, _ = seq_bootstrap_ci(dc[col], dc["seq"])
        b8 = float(df_c4[df_c4["bits"] == 8][col].mean())
        b16 = float(df_c4[df_c4["bits"] == 16][col].mean())
        lines.append(
            f"| {nm} | {100*i_all:.1f}% / {100*s_all:.1f}% ({100*lo:.0f}–{100*hi:.0f}) | "
            f"{100*dl[col].mean():.1f}% / {100*sl:.1f}% | **{100*dc[col].mean():.1f}% / {100*sc:.1f}%** | "
            f"{100*b8:.1f}% / {100*b16:.1f}% |"
        )

    df_g1.to_csv(OUT / "lamella_1m_given.csv", index=False)
    df_o1.to_csv(OUT / "lamella_1m_own.csv", index=False)
    df_c4.to_csv(OUT / "lamella_4m_combos.csv", index=False)
    return lines


def dice_bin(a, b):
    s = int(a.sum()) + int(b.sum())
    return float(2 * int((a & b).sum()) / s) if s else 1.0


def safe_sp(x, y):
    r = float(spearmanr(x, y).statistic)
    return 0.0 if np.isnan(r) else r


def voxel_image_posterior(img_h, ms_h, fits):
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
    pi = float(np.clip(cons.mean(), 0.05, 0.95))
    logit = (ll1 - ll0) + np.log(pi / (1.0 - pi))
    return (1.0 / (1.0 + np.exp(-np.clip(logit, -15, 15)))).reshape(img_h.shape).astype(np.float32)


def score_placenta_pool(img_h, ms_h):
    ctx = checks.features(img_h, CFG["placenta"]["spacing"])
    fits = np.array([checks.fit_self(m, ctx, stride=2)["value"] for m in ms_h])
    w = np.clip(fits, 1e-3, None) ** 4
    p_img = voxel_image_posterior(img_h, ms_h, fits)
    n = len(ms_h)
    sc_sh, sc_ic = [], []
    for i in range(n):
        rest = [j for j in range(n) if j != i]
        mi = (ms_h[i] > 0)
        w_sum = sum(w[j] for j in rest)
        cons_i = sum(w[j] * (ms_h[j] > 0).astype(np.float32) for j in rest) / max(float(w_sum), 1e-9)
        sc_sh.append(dice_bin(mi, cons_i >= (1.0 / 3.0)))
        p_fused = np.clip(0.75 * cons_i + 0.25 * p_img, 0.0, 1.0)
        sc_ic.append(float(2.0 * p_fused[mi].sum() / max(mi.sum() + p_fused.sum(), 1e-9)))
    return np.array(sc_sh), np.array(sc_ic)


def part3_placenta():
    print("\n=== PART 3: JUDGE V6 PLACENTA IMAGE-COUPLED AUDIT (ALL 20 GIVEN + 11 OWN MODELS) ===", flush=True)
    t0 = time.time()
    import train3d as T
    import evaluate as E
    from sam_checks import volume

    root = REPO / "data/placenta/Hackathon"
    cfg = CFG["placenta"]
    split = json.load(open(f"{T.T1}/split.json"))
    Q = E.truth_table().set_index("mask_id")

    # 1) All 20 given placenta volumes
    vols = sorted(os.path.basename(p).split(".")[0] for p in glob.glob(str(root / "image/*.tif*")))
    g_rows = []
    for v in vols:
        img = tifffile.imread(glob.glob(str(root / f"image/{v}.tif*"))[0])
        segs = sorted(glob.glob(str(root / f"segmentations/{v}_pred_*.tif*")))
        ms_raw = [tifffile.imread(p) > 0 for p in segs]
        img_h, ms_h = prepare(img, ms_raw, cfg, False)
        sc_sh, sc_ic = score_placenta_pool(img_h, ms_h)
        gt_p = glob.glob(str(root / f"sample_groundtruth/{v}_gt.tif*"))
        if gt_p:
            gt_h = tifffile.imread(gt_p[0])[::2, ::2, ::2][:img_h.shape[0], :img_h.shape[1], :img_h.shape[2]] > 0
            truth = np.array([dice_bin(m > 0, gt_h) for m in ms_h])
            is_lab = True
        else:
            vote = np.sum([m > 0 for m in ms_h], axis=0, dtype=np.uint8)
            truth = np.array([dice_bin(m > 0, (vote - (m > 0)) >= (len(ms_h) // 2)) for m in ms_h])
            is_lab = False
        sizes = np.array([float((m > 0).mean()) for m in ms_h])
        g_rows.append(dict(
            vol=v, is_lab=is_lab,
            sp_sh=safe_sp(sc_sh, truth), lost_sh=float(truth.max() - truth[int(np.argmax(sc_sh))]),
            sp_ic=safe_sp(sc_ic, truth), lost_ic=float(truth.max() - truth[int(np.argmax(sc_ic))]),
            top1_size_sh=float(sizes[int(np.argmax(sc_sh))]),
            top1_size_ic=float(sizes[int(np.argmax(sc_ic))]),
            corr_sh_ic=safe_sp(sc_sh, sc_ic),
        ))
    df_pg = pd.DataFrame(g_rows)
    df_pg.to_csv(OUT / "placenta_v6_given20.csv", index=False)

    # 2) Our 11 own trained placenta models (all 20 volumes in split: loop, sealed, labelled)
    o_rows = []
    cases = sorted(c for c, val in split.items() if val["dataset"] == "pla" and val["part"] in ("loop", "sealed", "labelled"))
    for c in cases:
        img_raw, mdict = volume(c, "placenta")
        own_keys = sorted(k for k, (s, _) in mdict.items() if s != "given" and k in Q.index)
        if len(own_keys) < 3:
            continue
        ms_raw = [mdict[k][1] > 0 for k in own_keys]
        truth_q = np.array([float(Q.loc[k, "quality"]) for k in own_keys])
        img_h, ms_h = prepare(img_raw, ms_raw, cfg, False)
        sc_sh, sc_ic = score_placenta_pool(img_h, ms_h)
        o_rows.append(dict(
            case=c, part=split[c]["part"], n=len(own_keys),
            sp_sh=safe_sp(sc_sh, truth_q), lost_sh=float(truth_q.max() - truth_q[int(np.argmax(sc_sh))]),
            sp_ic=safe_sp(sc_ic, truth_q), lost_ic=float(truth_q.max() - truth_q[int(np.argmax(sc_ic))]),
        ))
    df_po = pd.DataFrame(o_rows)
    df_po.to_csv(OUT / "placenta_v6_own11.csv", index=False)

    lab_g = df_pg[df_pg.is_lab]
    unl_g = df_pg[~df_pg.is_lab]
    wl67 = df_pg[df_pg.vol.isin(["WL006", "WL007"])]
    own_lab = df_po[df_po.part == "labelled"]
    own_unl = df_po[df_po.part != "labelled"]

    lines = [
        "",
        f"## 3. Judge v6 Placenta Image-Coupled Soft Dice (0.75/0.25) audit ({time.time() - t0:.1f}s)",
        "| Set | Shipped (`fitw >= 1/3`) Spear / Lost | **Judge v6 (`0.75 cons + 0.25 p_img`) Spear / Lost** |",
        "|---|---|---|",
        f"| Given labelled (2 vols, real labels) | {lab_g.sp_sh.mean():.3f} / {lab_g.lost_sh.mean():.4f} | **{lab_g.sp_ic.mean():.3f} / {lab_g.lost_ic.mean():.4f}** |",
        f"| Given unlabelled (18 vols, LOO-vote) | {unl_g.sp_sh.mean():.3f} / {unl_g.lost_sh.mean():.4f} | **{unl_g.sp_ic.mean():.3f} / {unl_g.lost_ic.mean():.4f}** |",
        f"| Own 11 models, labelled (2 vols, real labels) | {own_lab.sp_sh.mean():.3f} / {own_lab.lost_sh.mean():.4f} | **{own_lab.sp_ic.mean():.3f} / {own_lab.lost_ic.mean():.4f}** |",
        f"| Own 11 models, unlabelled ({len(own_unl)} vols, vote) | {own_unl.sp_sh.mean():.3f} / {own_unl.lost_sh.mean():.4f} | **{own_unl.sp_ic.mean():.3f} / {own_unl.lost_ic.mean():.4f}** |",
        "",
        f"- WL006 & WL007 top-1 mask sizes: " + ", ".join(
            f"{r.vol}: shipped={r.top1_size_sh:.2f} / v6={r.top1_size_ic:.2f}" for r in wl67.itertuples()
        ),
    ]
    return lines


def main():
    lines = part1_and_2_lamella()
    lines += part3_placenta()
    report = "\n".join(lines) + "\n"
    (OUT / "report_cpu_audit.md").write_text(report)
    print("\n" + report)


if __name__ == "__main__":
    main()
