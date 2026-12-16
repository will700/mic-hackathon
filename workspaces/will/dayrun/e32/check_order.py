# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E32c (test queue which-to-check-first, Yoel): which vesicle volumes should a lab check first? Yoel's play() (workspaces/yoel/lab-learns/learns.py,
imported unchanged) on the E32b setting: each of our 11 models as a lab, one mask per volume, score = Dice with the cross-half reference (e3sub_ens1_dice),
truth = vote Dice, bad = below the fair line. Orders: worst first, random, middle (next to halfway between good and bad answers so far). n = 3, 5, 10 checked;
answers wrong 0, 10, 20%; plain limit (careful = False). 200 draws per model and setting. Reports per order: accepted share of the whole list (median over models),
bad among the accepted (pooled over draws, median over models), and models whose bad share is above 10%. Placenta too.
usage (repo root): uv run workspaces/will/dayrun/e32/check_order.py -> e32/report_e32c.md"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(REPO, "workspaces/yoel/lab-learns"))
import evaluate as E  # noqa: E402
from learns import play  # noqa: E402  (Yoel's, imported unchanged)
Q = E.truth_table(); X = E.load_checks(); out = ["# E32c: which volumes a lab checks first (Yoel's play(), each of our 11 models as a lab; truth = vote, fair line)", ""]
for ds in ("vesicle", "placenta"):
    line = E.fair_line(ds)
    A = Q[(Q.dataset == ds) & (Q.source == "track1") & Q.part.isin(["loop", "sealed"])].merge(X[["e3sub_ens1_dice"]], left_on="mask_id", right_index=True).dropna()
    A = A.assign(bad=A.quality < line, recipe=A.mask_id.str.split("/").str[1]); rows = []
    for rec, D in A.groupby("recipe"):
        s, b = D.e3sub_ens1_dice.values, D.bad.values
        for order in ("worst first", "random", "middle"):
            for n in (3, 5, 10):
                for e in (0, .1, .2):
                    rng = np.random.default_rng(1000 * n + int(100 * e)); R = [play(s, b, n, order, e, False, rng) for _ in range(200)]
                    acc = np.array([r[0] for r in R]); na = sum(r[1] for r in R); nb = sum(r[2] for r in R)
                    rows.append(dict(rec=rec, order=order, n=n, e=e, acc=np.median(acc), bad=nb / na if na else np.nan))
    S = pd.DataFrame(rows)
    out += [f"## {ds}: {A.case.nunique()} volumes, bad = vote Dice below {line:.3f}", "", "| checked | answers wrong | order | accepted (median over models) | bad among accepted (median over models) | models above 10% bad |", "|---|---|---|---|---|---|"]
    for (n, e, order), g in S.groupby(["n", "e", "order"], sort=True):
        out.append(f"| {n} | {e:.0%} | {order} | {g.acc.median():.0%} | {g.bad.median():.1%} | {int((g.bad > .10).sum())} of {g.bad.notna().sum()} |")
    out.append("")
txt = "\n".join(out); open(os.path.join(HERE, "report_e32c.md"), "w").write(txt); print(txt)
