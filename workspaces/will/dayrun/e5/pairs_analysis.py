# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas"]
# ///
"""E5: with 1, 2 or 3 given 3D masks, does our models' consensus help as one more 'other mask'?

usage: uv run pairs_analysis.py          (reads data/_work/dayrun/pairs/ and truth.csv; loop + sealed volumes only)
Per volume, 30 random subsets of n given masks. Scores per mask in a subset:
  agree      : median Dice with the other masks of the subset (n >= 2)
  ens        : Dice with the majority of our models (E3)
  agree+ens  : median Dice over the other masks AND our models' majority
Jobs: spot (AUROC for the worst quarter of all given masks of the dataset, pooled over subsets) and pick (true Dice lost by taking the
top-scored mask of the subset instead of its best). Intervals: 1000 redraws of volumes, 95%; 'diff' = paired, agree+ens minus agree.
"""
import glob, json, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
DW = os.path.join(REPO, "data/_work/dayrun")


def auroc(score, bad):
    n1, n0 = bad.sum(), (~bad).sum()
    if n1 == 0 or n0 == 0: return np.nan
    r = pd.Series(-score).rank().values
    return (r[bad].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


Q = pd.read_csv(f"{DW}/truth.csv").set_index("mask_id")
out = ["# E5: our models' consensus as one more 'other mask' (given 3D masks, truth = vote)", ""]
for ds in ["vesicle", "placenta"]:
    P = [json.load(open(f)) for f in sorted(glob.glob(f"{DW}/pairs/*.json"))]
    P = [p for p in P if Q.loc[p["masks"][0], "dataset"] == ds and Q.loc[p["masks"][0], "part"] in ("loop", "sealed")]
    allq = np.concatenate([Q.loc[p["masks"], "quality"].to_numpy() for p in P]); cut = np.quantile(allq, .25)
    for n in [1, 2, 3, "all"]:
        rows = []
        for vi, p in enumerate(P):
            q = Q.loc[p["masks"], "quality"].to_numpy(); D = np.array(p["dice"]); e = np.array(p["ens"])
            rng = np.random.default_rng(vi)
            for s in range(1 if n == "all" else 30):
                sub = np.arange(len(q)) if n == "all" else rng.choice(len(q), n, replace=False)
                for a in sub:
                    oth = [D[a, b] for b in sub if b != a]
                    rows.append(dict(v=vi, s=s, q=q[a], ens=e[a], agree=np.median(oth) if oth else np.nan,
                                     agree_ens=np.median(oth + [e[a]])))
        R = pd.DataFrame(rows); R["bad"] = R.q < cut
        cols = ["ens"] + (["agree", "agree_ens"] if n == "all" or n > 1 else [])
        def stats(R):
            o = {}
            for c in cols:
                o[f"spot_{c}"] = auroc(R[c].to_numpy(), R.bad.to_numpy())
                if n == "all" or n > 1:
                    g = R.groupby(["v", "s"])
                    o[f"pick_{c}"] = g.apply(lambda d: d.q.max() - d.q.to_numpy()[np.argmax(d[c].to_numpy())], include_groups=False).groupby(level=0).mean().mean()
            if n == "all" or n > 1:
                o["pick_random"] = R.groupby(["v", "s"]).apply(lambda d: d.q.max() - d.q.mean(), include_groups=False).groupby(level=0).mean().mean()
            return o
        base = stats(R); vs = R.v.unique(); rng = np.random.default_rng(0); B = []
        for _ in range(300):
            pick = rng.choice(vs, len(vs)); Rb = pd.concat([R[R.v == v].assign(v=i) for i, v in enumerate(pick)]); B.append(stats(Rb))
        B = pd.DataFrame(B)
        out += [f"## {ds}, {n} given mask(s) ({len(P)} volumes)", "", "| measure | value (95%) |", "|---|---|"]
        for k, v in base.items():
            lo, hi = B[k].quantile([.025, .975]); out.append(f"| {k} | {v:.3f} ({lo:.3f} to {hi:.3f}) |")
        if n == "all" or n > 1:
            for j in ["spot", "pick"]:
                d = B[f"{j}_agree_ens"] - B[f"{j}_agree"]; out.append(f"| {j}: agree+ens minus agree | {base[f'{j}_agree_ens'] - base[f'{j}_agree']:+.3f} ({d.quantile(.025):+.3f} to {d.quantile(.975):+.3f}) |")
        out.append("")
txt = "\n".join(out); open(os.path.join(HERE, "report_e5.md"), "w").write(txt); print(txt)
