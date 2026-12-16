"""Fred's idea (16 Dec): Single locked check-half test of 'no stray enclosed islands' (>= 50 px, allowing vacuum in Pt).

Locked BEFORE touching the check half (67 images, 21 sequences):
  - Rule: any strictly interior 4-connected non-largest piece of background, Pt, lamella, or vacuum
    not touching the image edge and >= 95% surrounded by one host class, EXCLUDING vacuum inside Pt
    (real pores in Pt cap, Boltje 2025), with full-res area >= 50 pixels.
  - Ranking: applied after Fred's one-piece rule and before image fit (unless all remaining masks break it).
  - Never opens the 37 locked holdout images (reads DEV = 132 images only).

Evaluates:
  1. Ground-truth proofread hit rate (Top-1 of 4) on LOOK (65), CHECK (67, single locked test), and ALL DEV (132),
     for both Judge v5 (+ one-piece) and Yoel's Judge v6 (+ one-piece), plus 8-bit vs 16-bit and paired sequence CI.
  2. Real-lab 3-model-only test (model_1, model_2, model_3 without proofread): best-first, worst-first, wrong pixels.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "workspaces/fred/failures"))
sys.path.insert(0, str(ROOT / "workspaces/yoel/judge-audit"))
import viewer as v
import judge_v6 as J6

LOCKED_PX = 50  # locked before touching check half!


def measure_one(i):
    raw_img = v.read(v.rows[i]["image"])
    slot_for = {v.key[i][s]: s for s in "ABCD"}
    raw_ms = [v.read(v.rows[i][f"label_{slot_for[m]}"]).astype(np.uint8) for m in v.MAKERS]

    # Exact deterministic Judge v6 image-fit energies
    img_iqr, ms_d, _, _ = J6._prepare(raw_img, raw_ms, down=2, binary=False, iqr_norm=True)
    v6_e, _, _, _ = J6._energy_v6(img_iqr, ms_d, erode_r=3)

    # Full-resolution pixel accuracies vs proofread (for 3-model-only test)
    truth = raw_ms[0]
    accs = [float((m == truth).mean()) for m in raw_ms]

    # Fred's enclosed-islands measure (full resolution, excluding vacuum inside Pt)
    max_isl = []
    for m in raw_ms:
        mx = 0
        for cls_a in (0, 1, 2, 4):
            bw = (m == cls_a)
            if not bw.any():
                continue
            lab, n = ndi.label(bw)
            if n <= 1:
                continue
            sizes = np.bincount(lab.ravel())
            biggest = int(np.argmax(sizes[1:]) + 1)
            for c in range(1, n + 1):
                if c == biggest:
                    continue
                sz = int(sizes[c])
                if sz < 20:
                    continue
                comp = (lab == c)
                if comp[0, :].any() or comp[-1, :].any() or comp[:, 0].any() or comp[:, -1].any():
                    continue
                dil = ndi.binary_dilation(comp) & (~comp)
                nbrs = m[dil]
                counts = np.bincount(nbrs, minlength=5)
                dom = int(np.argmax(counts))
                if counts[dom] / max(len(nbrs), 1) < 0.95:
                    continue
                if cls_a == 4 and dom == 1:  # allow real vacuum pores inside Pt
                    continue
                if sz > mx:
                    mx = sz
        max_isl.append(mx)

    return dict(
        image=i,
        sequence=v.SEQ[i],
        bits=v.BITS[v.SEQ[i]],
        half="look" if v.SEQ[i] in v.LOOK_SEQ else "check",
        **{f"v6_{m}": float(v6_e[k]) for k, m in enumerate(v.MAKERS)},
        **{f"isl_{m}": int(max_isl[k]) for k, m in enumerate(v.MAKERS)},
        **{f"acc_{m}": float(accs[k]) for k, m in enumerate(v.MAKERS)},
    )


def apply_filters(base_scores, op_bad, isl_bad=None):
    sc = base_scores.copy()
    b1 = op_bad.copy()
    b1[b1.all(1)] = False
    sc = np.where(b1, sc - 1e12, sc)
    if isl_bad is not None:
        b2 = isl_bad.copy()
        rem = ~b1
        b2[(b2 | ~rem).all(1)] = False
        sc = np.where(b2, sc - 1e11, sc)
    return sc


def seq_stats(credit, seqs, base_credit=None):
    s = pd.Series(credit).groupby(seqs).mean()
    rng = np.random.default_rng(0)
    idx = rng.integers(0, len(s), (5000, len(s)))
    mean_seq = float(s.mean())
    out = dict(
        right=float(credit.sum()),
        n=len(credit),
        pct_img=100.0 * float(credit.mean()),
        pct_seq=100.0 * mean_seq,
    )
    if base_credit is not None:
        sb = pd.Series(base_credit).groupby(seqs).mean()
        diff = (s - sb).to_numpy()
        bs = diff[idx].mean(1)
        out["delta_seq"] = 100.0 * float(diff.mean())
        out["ci_lo"] = 100.0 * float(np.percentile(bs, 2.5))
        out["ci_hi"] = 100.0 * float(np.percentile(bs, 97.5))
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as p:
        df = pd.DataFrame(list(p.map(measure_one, v.DEV)))
    df.to_csv("fred_islands_dev_132.csv", index=False)

    # Load Judge v5 scores (seed 0 + 5-seed mean) from seeds_scores.npz
    npz = np.load(Path(__file__).resolve().parents[1] / "seeds_scores.npz")
    fit_all, bor_all, made_all = npz["fit"], npz["border"], npz["made"]
    v5_seeds = np.zeros((5, len(v.DEV), 4), dtype=float)
    for j in range(len(v.DEV)):
        pos = {str(m): k for k, m in enumerate(made_all[j])}
        order = [pos[m] for m in v.MAKERS]
        for s in range(5):
            v5_seeds[s, j] = fit_all[j, s, order] - bor_all[j, order]
    assert np.allclose(v5_seeds[0], v.MEASURES[v.JUDGE], rtol=1e-5), "v5 seed 0 mismatch"

    v6_mat = df[[f"v6_{m}" for m in v.MAKERS]].to_numpy()
    isl_mat = df[[f"isl_{m}" for m in v.MAKERS]].to_numpy()
    acc_mat = df[[f"acc_{m}" for m in v.MAKERS]].to_numpy()
    op_bad = v.MEASURES["lamella in one piece"] < 0
    isl_bad_50 = isl_mat >= LOCKED_PX
    seqs = df["sequence"].to_numpy()
    bits = df["bits"].to_numpy()
    is_look = (df["half"] == "look").to_numpy()
    is_check = ~is_look

    print(f"=== FRED'S ENCLOSED-ISLANDS RULE (LOCKED >= {LOCKED_PX} px, allowing vacuum in Pt) ===")
    print(f"Proofread masks breaking >= {LOCKED_PX} px: look={int(isl_bad_50[is_look, 0].sum())}/65, check={int(isl_bad_50[is_check, 0].sum())}/67, all={int(isl_bad_50[:, 0].sum())}/132")
    if isl_bad_50[is_check, 0].any():
        bad_pr = df[is_check & isl_bad_50[:, 0]][["image", "sequence", "bits", "isl_proofread"]]
        print("  Proofread breaks on check:\n", bad_pr.to_string(index=False))

    def top1(sc):
        top = sc == sc.max(1, keepdims=True)
        return top[:, 0] / top.sum(1)

    c_v5_base = top1(apply_filters(v5_seeds[0], op_bad))
    c_v5_isl = top1(apply_filters(v5_seeds[0], op_bad, isl_bad_50))
    c_v6_base = top1(apply_filters(v6_mat, op_bad))
    c_v6_isl = top1(apply_filters(v6_mat, op_bad, isl_bad_50))

    print("\n--- 1. GROUND-TRUTH PROOFREAD HIT RATE (Top-1 of 4) ---")
    rows = []
    for part_name, mask in [("LOOK (65 / 21 seq)", is_look), ("CHECK (67 / 21 seq) [LOCKED]", is_check), ("ALL DEV (132 / 42 seq)", np.ones(len(df), bool)),
                            ("CHECK 8-bit (56 / 18 seq)", is_check & (bits == 8)), ("CHECK 16-bit (11 / 3 seq)", is_check & (bits == 16)),
                            ("ALL 8-bit (113 / 36 seq)", bits == 8), ("ALL 16-bit (19 / 6 seq)", bits == 16)]:
        for label, c, cb in [
            ("Judge v5 + Fred 1pc", c_v5_base, None),
            ("Judge v5 + Fred 1pc + Fred islands>=50", c_v5_isl, c_v5_base),
            ("Yoel Judge v6 (+ Fred 1pc)", c_v6_base, None),
            ("Yoel Judge v6 + Fred islands>=50", c_v6_isl, c_v6_base),
        ]:
            st = seq_stats(c[mask], seqs[mask], cb[mask] if cb is not None else None)
            st["part"] = part_name
            st["model"] = label
            rows.append(st)
    res_df = pd.DataFrame(rows)[["part", "model", "right", "n", "pct_img", "pct_seq", "delta_seq", "ci_lo", "ci_hi"]]
    pd.set_option("display.width", 300)
    print(res_df.round(2).to_string(index=False))

    # Fixed / broken images on CHECK and ALL
    for tag, c_new, c_old in [("Judge v5 + Fred islands>=50", c_v5_isl, c_v5_base), ("Judge v6 + Fred islands>=50", c_v6_isl, c_v6_base)]:
        f_chk = np.flatnonzero(is_check & (c_new > c_old))
        b_chk = np.flatnonzero(is_check & (c_new < c_old))
        print(f"\n{tag} on CHECK:")
        print("  fixed :", " ".join(f"{df.image.iloc[j]}/{seqs[j]}({bits[j]}b)" for j in f_chk) or "none")
        print("  broken:", " ".join(f"{df.image.iloc[j]}/{seqs[j]}({bits[j]}b)" for j in b_chk) or "none")

    # 5-seed check for v5 on CHECK and ALL
    v5_5s_base = np.mean([seq_stats(top1(apply_filters(v5_seeds[s], op_bad))[is_check], seqs[is_check])["pct_seq"] for s in range(5)])
    v5_5s_isl = np.mean([seq_stats(top1(apply_filters(v5_seeds[s], op_bad, isl_bad_50))[is_check], seqs[is_check])["pct_seq"] for s in range(5)])
    print(f"\nJudge v5 5-seed mean on CHECK: base={v5_5s_base:.2f}% seq -> with Fred islands>=50={v5_5s_isl:.2f}% seq ({v5_5s_isl - v5_5s_base:+.2f} pts)")

    print("\n--- 2. REAL-LAB 3-MODEL-ONLY TEST (model_1, model_2, model_3 — no proofread mask) ---")
    m_v6 = v6_mat[:, 1:]
    m_op = op_bad[:, 1:]
    m_isl = isl_bad_50[:, 1:]
    m_acc = acc_mat[:, 1:]
    for part_name, mask in [("LOOK (65)", is_look), ("CHECK (67)", is_check), ("ALL DEV (132)", np.ones(len(df), bool))]:
        for label, sc in [
            ("Yoel Judge v6 (3 models)", apply_filters(m_v6, m_op)),
            ("Yoel Judge v6 + Fred islands>=50 (3 models)", apply_filters(m_v6, m_op, m_isl)),
        ]:
            pick = np.argmax(sc[mask], axis=1)
            a = m_acc[mask]
            best_hit = (a[np.arange(len(pick)), pick] >= a.max(1) - 1e-12).mean()
            worst_hit = (a[np.arange(len(pick)), pick] <= a.min(1) + 1e-12).mean()
            wrong_px = (1.0 - a[np.arange(len(pick)), pick]).mean()
            print(f"  {part_name:14s} | {label:44s} | best-first={100*best_hit:5.1f}% | worst-first={100*worst_hit:5.1f}% | mean wrong px={100*wrong_px:.3f}%")
