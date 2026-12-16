"""Fred's idea (16 Dec): no stray enclosed islands, built from the c02 tags (img_0003, 0022, 0094). Look half only.

An interior enclosed island is a non-largest 4-connected piece of class A (background, Pt, lamella, or vacuum)
that does not touch the image edge and has >= 95% of its 4-neighbour boundary in a single host class B.
Full resolution (same as the one-piece rule). Masks breaking the rule go behind masks that pass (unless all 4 break it).

Fixed list before seeing any scores:
  pt_lam_{20,50,100}      only Pt enclosed by lamella, or lamella enclosed by Pt (size >= 20, 50, 100 px)
  any_novacpt_{20,50,100} any interior enclosed island EXCEPT vacuum inside Pt (real pores in Pt cap, Boltje 2025)
Evaluated alone before version 5 and stacked with the one-piece rule, over 5 seeds (seeds_scores.npz).
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import viewer as v

LOOK_IDX = np.flatnonzero(v.IS_LOOK)
LOOK = [v.DEV[j] for j in LOOK_IDX]
SEEDS = range(5)
SIZES = (20, 50, 100)


def measure(i):
    rec = []
    for s in "ABCD":
        maker = v.key[i][s]
        m = v.read(v.rows[i][f"label_{s}"]).astype(np.uint8)
        pt_lam_max = 0
        any_max = 0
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
                if (cls_a == 1 and dom == 2) or (cls_a == 2 and dom == 1):
                    pt_lam_max = max(pt_lam_max, sz)
                if not (cls_a == 4 and dom == 1):  # allow vacuum pores inside Pt
                    any_max = max(any_max, sz)
        rec.append(dict(image=i, mask=maker, pt_lam_max=pt_lam_max, any_novacpt_max=any_max))
    return rec


if __name__ == "__main__":
    csv_path = Path("islands_scores_look.csv")
    if csv_path.exists() and "--recompute" not in sys.argv:
        t = pd.read_csv(csv_path)
    else:
        with ProcessPoolExecutor(4) as p:
            t = pd.DataFrame([r for x in p.map(measure, LOOK) for r in x])
        t.to_csv(csv_path, index=False)

    # Load version 5 scores over seeds 0..4 (reordering each image's shuffled slots into v.MAKERS order)
    npz = np.load(Path(__file__).resolve().parents[1] / "seeds_scores.npz")
    fit_all, bor_all, made_all = npz["fit"], npz["border"], npz["made"]
    scores_all = np.zeros((len(SEEDS), len(LOOK_IDX), len(v.MAKERS)), dtype=float)
    for idx_out, j in enumerate(LOOK_IDX):
        pos = {str(m): k for k, m in enumerate(made_all[j])}
        order = [pos[m] for m in v.MAKERS]
        for s in SEEDS:
            scores_all[s, idx_out] = fit_all[j, s, order] - bor_all[j, order]
    assert np.allclose(scores_all[0], v.MEASURES[v.JUDGE][v.IS_LOOK], rtol=1e-5), "seed 0 mismatch"

    seq = np.array([v.SEQ[i] for i in LOOK])
    b16 = np.array([v.BITS[v.SEQ[i]] == 16 for i in LOOK])
    fair = lambda c: pd.Series(c).groupby(seq).mean().mean()

    op_bad = v.MEASURES["lamella in one piece"][v.IS_LOOK] < 0
    op_bad[op_bad.all(1)] = False

    pt_lam_mat = t.pivot(index="image", columns="mask", values="pt_lam_max").loc[LOOK, v.MAKERS].to_numpy()
    any_mat = t.pivot(index="image", columns="mask", values="any_novacpt_max").loc[LOOK, v.MAKERS].to_numpy()

    rules = [("version 5", np.zeros_like(op_bad))]
    for sz in SIZES:
        rules.append((f"pt_lam >= {sz}px", pt_lam_mat >= sz))
    for sz in SIZES:
        rules.append((f"any_novacpt >= {sz}px", any_mat >= sz))

    out = []
    for use_op in (False, True):
        base = None
        for name, isl_bad in rules:
            pr_breaks = int(isl_bad[:, 0].sum())
            C = []
            for s in SEEDS:
                sc = scores_all[s].copy()
                # Apply one-piece first (if enabled), then islands rule inside remaining tied tier
                # Equivalently: tier 0 = passes both, tier 1 = fails islands only (or fails one-piece), etc.
                # Clean lexicographic filter: drop masks failing one-piece (unless all fail), then drop masks failing islands (unless all remaining fail).
                if use_op:
                    b1 = op_bad.copy()
                    sc = np.where(b1, sc - 1e12, sc)
                b2 = isl_bad.copy()
                if use_op:
                    # Only apply islands filter among masks that passed one-piece (or all if all broke one-piece)
                    rem = ~op_bad
                    all_rem_bad = (b2 | ~rem).all(1)
                    b2[all_rem_bad] = False
                else:
                    b2[b2.all(1)] = False
                sc = np.where(b2, sc - 1e11, sc)
                top = sc == sc.max(1, keepdims=True)
                C.append(top[:, 0] / top.sum(1))
            if base is None:
                base = C[0]
            f = np.flatnonzero(C[0] > base)
            b = np.flatnonzero(C[0] < base)
            out.append(dict(
                one_piece=use_op, version=name, pr_breaks=pr_breaks,
                right=C[0].sum(), fairer=fair(C[0]), r16=C[0][b16].sum(),
                right_5s=np.mean([c.sum() for c in C]), fairer_5s=np.mean([fair(c) for c in C]),
                fixed=" ".join(f"{LOOK[j]}/{seq[j]}" for j in f),
                broken=" ".join(f"{LOOK[j]}/{seq[j]}" for j in b),
            ))
    pd.set_option("display.width", 300, "display.max_colwidth", 200)
    print(pd.DataFrame(out).round(3).to_string(index=False))
