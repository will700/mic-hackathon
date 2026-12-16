"""Test Fred's enclosed-islands rule on top of Yoel's Judge v6 lamella scorer. Strictly LOOK half only (n=65, 21 sequences)."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "workspaces/fred/failures"))
sys.path.insert(0, str(ROOT / "workspaces/yoel/judge-audit"))
import viewer as v
import judge_v6 as J6

LOOK_IDX = np.flatnonzero(v.IS_LOOK)
LOOK = [v.DEV[j] for j in LOOK_IDX]
seq = np.array([v.SEQ[i] for i in LOOK])
b16 = np.array([v.BITS[v.SEQ[i]] == 16 for i in LOOK])
fair = lambda c: pd.Series(c).groupby(seq).mean().mean()

# Re-use already computed look-half enclosed-island sizes from islands_test.py
isl = pd.read_csv(Path(__file__).resolve().parent / "islands_scores_look.csv")
any_mat = isl.pivot(index="image", columns="mask", values="any_novacpt_max").loc[LOOK, v.MAKERS].to_numpy()
op_bad = v.MEASURES["lamella in one piece"][v.IS_LOOK] < 0
op_bad[op_bad.all(1)] = False

# Compute exact deterministic Judge v6 energies on LOOK half only (using v.MAKERS order; _energy_v6 is permutation-invariant)
v6_e = np.zeros((len(LOOK), len(v.MAKERS)), dtype=float)
for idx_out, i in enumerate(LOOK):
    raw_img = v.read(v.rows[i]["image"])
    slot_for = {v.key[i][s]: s for s in "ABCD"}
    raw_ms = [v.read(v.rows[i][f"label_{slot_for[m]}"]).astype(np.uint8) for m in v.MAKERS]
    img_iqr, ms_d, _, _ = J6._prepare(raw_img, raw_ms, down=2, binary=False, iqr_norm=True)
    e, _, _, _ = J6._energy_v6(img_iqr, ms_d, erode_r=3)
    v6_e[idx_out] = e

def eval_scores(sc, base=None):
    top = sc == sc.max(1, keepdims=True)
    c = top[:, 0] / top.sum(1)
    f = np.flatnonzero(c > base) if base is not None else []
    b = np.flatnonzero(c < base) if base is not None else []
    return c, dict(
        right=float(c.sum()),
        pct_img=float(100 * c.mean()),
        pct_seq=float(100 * fair(c)),
        r16=float(c[b16].sum()),
        r8=float(c[~b16].sum()),
        fixed=" ".join(f"{LOOK[j]}/{seq[j]}" for j in f),
        broken=" ".join(f"{LOOK[j]}/{seq[j]}" for j in b),
    )

# Baseline v6 alone, v6 + one-piece, v6 + one-piece + islands (>=20, >=50, >=100)
rows = []
c_v6, r_v6 = eval_scores(v6_e)
rows.append(dict(version="Judge v6 alone (no one-piece)", **r_v6))

sc_op = np.where(op_bad, v6_e - 1e12, v6_e)
c_base, r_base = eval_scores(sc_op)
rows.append(dict(version="Judge v6 (with one-piece, as built)", **r_base))

for sz in (20, 50, 100):
    isl_bad = (any_mat >= sz).copy()
    rem = ~op_bad
    isl_bad[(isl_bad | ~rem).all(1)] = False
    sc = np.where(isl_bad, sc_op - 1e11, sc_op)
    _, r = eval_scores(sc, base=c_base)
    rows.append(dict(version=f"Judge v6 + islands >= {sz}px", **r))

pd.set_option("display.width", 300, "display.max_colwidth", 200)
print(pd.DataFrame(rows).round(2).to_string(index=False))

# Also list which look images Judge v6 still fails on!
fail_idx = np.flatnonzero(c_base < 1.0)
print(f"\nJudge v6 still fails on {len(fail_idx)} of {len(LOOK)} look images:")
for j in fail_idx:
    pick = v.MAKERS[int(np.argmax(sc_op[j]))]
    isl_sz = dict(zip(v.MAKERS, any_mat[j].tolist()))
    print(f"  {LOOK[j]} ({seq[j]}, {v.BITS[seq[j]]}b): pick={pick:8s} | max_island_px={isl_sz}")
