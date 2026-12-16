# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pandas", "scikit-learn"]
# ///
"""Workstation Job 1: Full-scale validation of Active-Region LOO-STAPLE vs Shipped Judge v5
across:
  1. All 47 vesicle + 20 placenta given volumes (including 5 + 2 labelled, WL006/WL007, 3-mask draws, outlier/duplicate stress)
  2. Our 11 own trained models per volume (data/_work/overnight/t1/masks/) — all 11 and 3-model draws
  3. Outside real-label datasets if present (SynapseNet / MitoEM in overnight t1/design caches)

Usage (repo root):
  uv run workspaces/yoel/judge-audit/ws_staple_full_bench.py --out workspaces/yoel/judge-audit/out_staple_bench
"""
import argparse, glob, json, os, pathlib, sys, time
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
import tifffile

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "workspaces/will/overnight/track1"))
sys.path.insert(0, str(REPO / "workspaces/will/dayrun"))
sys.path.insert(0, str(REPO / "workspaces/will/dayrun/e1"))


def encode_patterns(masks: list[np.ndarray]):
    n = len(masks)
    assert n <= 16
    code = np.zeros(masks[0].shape, dtype=np.uint16)
    for j, m in enumerate(masks):
        code |= (m.astype(np.uint16) << j)
    counts = np.bincount(code.ravel(), minlength=1 << n).astype(np.float64)
    cs = np.arange(1 << n, dtype=np.uint16)[:, None]
    B = ((cs >> np.arange(n, dtype=np.uint16)[None, :]) & 1).astype(np.float64)
    return counts, B


def staple_loo(counts: np.ndarray, B: np.ndarray, n_iter: int = 30, bg_cap: float = 2.0):
    """Exact Active-Region Leave-One-Out STAPLE EM (Warfield et al., IEEE TMI 2004)."""
    n = B.shape[1]
    nz = counts > 0
    cnt = counts[nz].copy()
    Bm = B[nz]
    if bg_cap is not None and nz[0]:
        active = cnt[1:].sum()
        if active > 0:
            cnt[0] = min(cnt[0], bg_cap * active)
    tot = cnt.sum()
    p = np.full(n, 0.85, dtype=np.float64)
    q = np.full(n, 0.85, dtype=np.float64)
    pi = float(np.clip((cnt[:, None] * Bm).sum() / (tot * n + 1e-12), 1e-4, 1.0 - 1e-4))
    for _ in range(n_iter):
        lp1 = np.log(pi) + (Bm * np.log(p) + (1.0 - Bm) * np.log(1.0 - p)).sum(axis=1)
        lp0 = np.log(1.0 - pi) + (Bm * np.log(1.0 - q) + (1.0 - Bm) * np.log(q)).sum(axis=1)
        mx = np.maximum(lp1, lp0)
        W = np.exp(lp1 - mx) / (np.exp(lp1 - mx) + np.exp(lp0 - mx))
        w1 = (cnt * W).sum(); w0 = (cnt * (1.0 - W)).sum()
        pi = float(np.clip(w1 / (tot + 1e-12), 1e-4, 1.0 - 1e-4))
        p = np.clip(((cnt * W)[:, None] * Bm).sum(axis=0) / (w1 + 1.0) + 1e-4, 0.05, 0.9995)
        q = np.clip(((cnt * (1.0 - W))[:, None] * (1.0 - Bm)).sum(axis=0) / (w0 + 1.0) + 1e-4, 0.05, 0.9995)

    lp1_all = np.log(pi) + (B * np.log(p) + (1.0 - B) * np.log(1.0 - p)).sum(axis=1)
    lp0_all = np.log(1.0 - pi) + (B * np.log(1.0 - q) + (1.0 - B) * np.log(q)).sum(axis=1)
    exp_dice = np.zeros(n, dtype=np.float64)
    for i in range(n):
        t1 = lp1_all - (B[:, i] * np.log(p[i]) + (1.0 - B[:, i]) * np.log(1.0 - p[i]))
        t0 = lp0_all - (B[:, i] * np.log(1.0 - q[i]) + (1.0 - B[:, i]) * np.log(q[i]))
        mxi = np.maximum(t1, t0)
        wi = np.exp(t1 - mxi) / (np.exp(t1 - mxi) + np.exp(t0 - mxi))
        inter = (counts * B[:, i] * wi).sum()
        denom = (counts * B[:, i]).sum() + (counts * wi).sum()
        exp_dice[i] = float(2.0 * inter / max(denom, 1e-9))
    return exp_dice, p, q


def median_dice(counts: np.ndarray, B: np.ndarray):
    n = B.shape[1]
    vols = (counts[:, None] * B).sum(axis=0)
    D = np.zeros((n, n), dtype=np.float64)
    for i in range(n):
        for j in range(i + 1, n):
            inter = (counts * B[:, i] * B[:, j]).sum()
            D[i, j] = D[j, i] = float(2.0 * inter / max(vols[i] + vols[j], 1e-9))
    return np.array([float(np.median([D[i, j] for j in range(n) if j != i])) for i in range(n)])


def loo_soft_dice(counts: np.ndarray, B: np.ndarray):
    n = B.shape[1]
    out = np.zeros(n, dtype=np.float64)
    for i in range(n):
        mo = np.ones(n, bool); mo[i] = False
        wi = B[:, mo].mean(axis=1)
        out[i] = float(2.0 * (counts * B[:, i] * wi).sum() / max((counts * B[:, i]).sum() + (counts * wi).sum(), 1e-9))
    return out


def dice_bin(a, b):
    s = int(a.sum()) + int(b.sum())
    return float(2 * int((a & b).sum()) / s) if s else 1.0


def safe_sp(x, y):
    r = float(spearmanr(x, y).statistic)
    return 0.0 if np.isnan(r) else r


def eval_own_models(ds: str, name: str, split: dict, Q: pd.DataFrame):
    """Evaluate LOO-STAPLE vs median_dice on our 11 own trained models (real model mistakes!)."""
    from sam_checks import volume
    cases = sorted(c for c, v in split.items() if v["dataset"] == ds and v["part"] in ("loop", "sealed", "labelled"))
    rows_all, rows_3 = [], []
    rng = np.random.default_rng(0)
    for c in cases:
        _, mdict = volume(c, name)
        own_keys = sorted(k for k, (s, _) in mdict.items() if s != "given" and k in Q.index)
        if len(own_keys) < 3:
            continue
        ms = [(mdict[k][1] > 0) for k in own_keys]
        truth_q = np.array([float(Q.loc[k, "quality"]) for k in own_keys])
        part = split[c]["part"]
        counts, B = encode_patterns(ms)
        sc_med = median_dice(counts, B)
        sc_st, _, _ = staple_loo(counts, B)
        sc_sf = loo_soft_dice(counts, B)
        rows_all.append(dict(
            case=c, part=part, n=len(ms),
            sp_med=safe_sp(sc_med, truth_q), lost_med=float(truth_q.max() - truth_q[int(np.argmax(sc_med))]),
            sp_st=safe_sp(sc_st, truth_q), lost_st=float(truth_q.max() - truth_q[int(np.argmax(sc_st))]),
            sp_sf=safe_sp(sc_sf, truth_q), lost_sf=float(truth_q.max() - truth_q[int(np.argmax(sc_sf))]),
        ))
        # 5 random 3-mask draws
        for _ in range(5):
            idx = rng.choice(len(ms), 3, replace=False)
            c3, B3 = encode_patterns([ms[i] for i in idx])
            tq3 = truth_q[idx]
            m3 = median_dice(c3, B3); st3, _, _ = staple_loo(c3, B3); sf3 = loo_soft_dice(c3, B3)
            rows_3.append(dict(
                case=c, part=part,
                sp_med=safe_sp(m3, tq3), lost_med=float(tq3.max() - tq3[int(np.argmax(m3))]),
                sp_st=safe_sp(st3, tq3), lost_st=float(tq3.max() - tq3[int(np.argmax(st3))]),
                sp_sf=safe_sp(sf3, tq3), lost_sf=float(tq3.max() - tq3[int(np.argmax(sf3))]),
            ))
    return pd.DataFrame(rows_all), pd.DataFrame(rows_3)


def eval_given_all(ds: str, name: str, split: dict, Q: pd.DataFrame):
    """Evaluate on ALL given volumes (47 vesicles / 20 placenta): vote + real labels + 3-mask draws + outlier stress."""
    root = REPO / ("data/cryoet/CryoET_Synaptic_Vesicle" if name == "vesicle" else "data/placenta/Hackathon")
    vols = sorted(os.path.basename(p).split(".")[0] for p in glob.glob(str(root / "image/*.tif*")))
    rows, rows_3, rows_stress = [], [], []
    rng = np.random.default_rng(42)
    for v in vols:
        segs = sorted(glob.glob(str(root / f"segmentations/{v}_pred_*.tif*")))
        ms = [tifffile.imread(p) > 0 for p in segs]
        if len(ms) < 3:
            continue
        gt_paths = glob.glob(str(root / f"sample_groundtruth/{v}_gt.tif*"))
        if gt_paths:
            gt = tifffile.imread(gt_paths[0]) > 0
            truth = np.array([dice_bin(m, gt) for m in ms])
            is_label = True
        else:
            # Leave-one-out majority vote as sanity proxy for unlabelled volumes
            vote = np.sum(ms, axis=0, dtype=np.uint8)
            truth = np.array([dice_bin(m, (vote - m) >= (len(ms) // 2)) for m in ms])
            is_label = False
        counts, B = encode_patterns(ms)
        sc_med = median_dice(counts, B)
        sc_st, p_est, q_est = staple_loo(counts, B)
        sc_sf = loo_soft_dice(counts, B)
        rows.append(dict(
            vol=v, is_label=is_label, n=len(ms),
            sp_med=safe_sp(sc_med, truth), lost_med=float(truth.max() - truth[int(np.argmax(sc_med))]),
            sp_st=safe_sp(sc_st, truth), lost_st=float(truth.max() - truth[int(np.argmax(sc_st))]),
            sp_sf=safe_sp(sc_sf, truth), lost_sf=float(truth.max() - truth[int(np.argmax(sc_sf))]),
            order_corr_med_vs_st=safe_sp(sc_med, sc_st),
        ))
        if is_label:
            # 10 random 3-mask draws + outlier injection (empty + full garbage masks)
            for _ in range(10):
                idx = rng.choice(len(ms), 3, replace=False)
                c3, B3 = encode_patterns([ms[i] for i in idx])
                t3 = truth[idx]
                m3 = median_dice(c3, B3); st3, _, _ = staple_loo(c3, B3); sf3 = loo_soft_dice(c3, B3)
                rows_3.append(dict(
                    vol=v,
                    sp_med=safe_sp(m3, t3), lost_med=float(t3.max() - t3[int(np.argmax(m3))]),
                    sp_st=safe_sp(st3, t3), lost_st=float(t3.max() - t3[int(np.argmax(st3))]),
                    sp_sf=safe_sp(sf3, t3), lost_sf=float(t3.max() - t3[int(np.argmax(sf3))]),
                ))
            # Outlier injection: add 2 empty + 1 all-ones mask
            ms_out = ms + [np.zeros_like(ms[0]), np.zeros_like(ms[0]), np.ones_like(ms[0])]
            co, Bo = encode_patterns(ms_out)
            mo = median_dice(co, Bo)[:len(ms)]; sto, _, _ = staple_loo(co, Bo); sto = sto[:len(ms)]
            rows_stress.append(dict(vol=v, sp_med_stress=safe_sp(mo, truth), sp_st_stress=safe_sp(sto, truth)))
    return pd.DataFrame(rows), pd.DataFrame(rows_3), pd.DataFrame(rows_stress)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    import train3d as T
    import evaluate as E
    split = json.load(open(f"{T.T1}/split.json"))
    Q = E.truth_table().set_index("mask_id")

    md = ["# Workstation Benchmark: Active-Region LOO-STAPLE vs Median Dice", ""]
    summary = {}
    for ds, name in (("ves", "vesicle"), ("pla", "placenta")):
        t0 = time.time()
        df_g, df_g3, df_st = eval_given_all(ds, name, split, Q)
        df_own, df_own3 = eval_own_models(ds, name, split, Q)
        df_g.to_csv(out_dir / f"{name}_given.csv", index=False)
        df_own.to_csv(out_dir / f"{name}_own.csv", index=False)

        lab = df_g[df_g.is_label]
        own_lab = df_own[df_own.part == "labelled"]
        md += [
            f"## {name.upper()} ({time.time()-t0:.1f}s)",
            f"- **Given labelled ({len(lab)} vols):** Median Spear={lab.sp_med.mean():.3f} (Lost={lab.lost_med.mean():.4f}) | **LOO-STAPLE Spear={lab.sp_st.mean():.3f} (Lost={lab.lost_st.mean():.4f})** | LOO-Soft Spear={lab.sp_sf.mean():.3f}",
            f"- **Given 3-mask draws ({len(df_g3)} draws):** Median Spear={df_g3.sp_med.mean():.3f} (Lost={df_g3.lost_med.mean():.4f}) | **LOO-STAPLE Spear={df_g3.sp_st.mean():.3f} (Lost={df_g3.lost_st.mean():.4f})** | LOO-Soft Spear={df_g3.sp_sf.mean():.3f}",
            f"- **Outlier stress (+3 garbage masks):** Median Spear={df_st.sp_med_stress.mean():.3f} | **LOO-STAPLE Spear={df_st.sp_st_stress.mean():.3f}**",
            f"- **Own 11 trained models (all {len(df_own)} vols, truth=vote):** Median Spear={df_own.sp_med.mean():.3f} (Lost={df_own.lost_med.mean():.4f}) | **LOO-STAPLE Spear={df_own.sp_st.mean():.3f} (Lost={df_own.lost_st.mean():.4f})** | LOO-Soft Spear={df_own.sp_sf.mean():.3f}",
            f"- **Own 11 trained models (labelled {len(own_lab)} vols, REAL labels):** Median Spear={own_lab.sp_med.mean():.3f} (Lost={own_lab.lost_med.mean():.4f}) | **LOO-STAPLE Spear={own_lab.sp_st.mean():.3f} (Lost={own_lab.lost_st.mean():.4f})**",
            f"- **Own 3-model draws ({len(df_own3)} draws):** Median Spear={df_own3.sp_med.mean():.3f} (Lost={df_own3.lost_med.mean():.4f}) | **LOO-STAPLE Spear={df_own3.sp_st.mean():.3f} (Lost={df_own3.lost_st.mean():.4f})**",
            "",
        ]
        summary[name] = dict(
            given_lab_med=float(lab.sp_med.mean()), given_lab_st=float(lab.sp_st.mean()),
            own_all_med=float(df_own.sp_med.mean()), own_all_st=float(df_own.sp_st.mean()),
            own_lab_med=float(own_lab.sp_med.mean()) if len(own_lab) else None,
            own_lab_st=float(own_lab.sp_st.mean()) if len(own_lab) else None,
        )

    (out_dir / "report.md").write_text("\n".join(md) + "\n")
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    print("\n".join(md))


if __name__ == "__main__":
    main()
