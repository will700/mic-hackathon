# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas"]
# ///
"""E15: how many multi-mask volumes does the reference need? Learning curve on vesicles and placenta.

usage: uv run curve.py ves|pla     -> data/_work/dayrun/e15/{ds}.csv ;  uv run curve.py report -> e15/report_e15.md
Train u2d_s0 on the vote of the given masks of the first N loop volumes of half 0 (N = 2, 5, 10, all), predict the loop volumes of half 1, score every given mask
there by its Dice with the reference. Truth = vote of the given masks. Order inside a volume and spot (worst quarter), volumes count once. One seed per N.
"""
import json, os, sys, time
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/will/overnight/track1")); sys.path.insert(0, os.path.join(HERE, "../e1")); sys.path.insert(0, os.path.join(HERE, ".."))
OUT = os.path.join(REPO, "data/_work/dayrun/e15")


def main(ds):
    import torch, train3d as T
    from sam_checks import volume
    name = {"ves": "vesicle", "pla": "placenta"}[ds]
    split = json.load(open(f"{T.T1}/split.json"))
    tr_all = sorted(c for c, v in split.items() if v["dataset"] == ds and v["part"] == "loop" and v["half"] == 0)
    te = sorted(c for c, v in split.items() if v["dataset"] == ds and v["part"] == "loop" and v["half"] == 1)
    data = {c: T.load(c) for c in tr_all + te}
    given = {c: {k: m > 0 for k, (s, m) in volume(c, name)[1].items() if s == "given"} for c in te}
    rows = []; os.makedirs(OUT, exist_ok=True)
    for n in sorted({2, 5, 10, len(tr_all)}):
        if n > len(tr_all): continue
        R = T.RECIPES["u2d_s0"]; t0 = time.time(); net = T.train(ds, R, [data[c] for c in tr_all[:n]])
        for c in te:
            p = T.predict(net, R, ds, np.ascontiguousarray(data[c][0])) >= 0.5
            for k, m in given[c].items(): rows.append(dict(ds=name, n=n, case=c, mask_id=k, ref=2 * (m & p).sum() / max(m.sum() + p.sum(), 1)))
        print(ds, n, f"{time.time() - t0:.0f}s", flush=True); del net; torch.cuda.empty_cache()
        pd.DataFrame(rows).to_csv(f"{OUT}/{ds}.csv", index=False)


def report():
    import evaluate as E
    Q = pd.read_csv(f"{E.DW}/truth.csv").set_index("mask_id").quality
    D = pd.concat([pd.read_csv(f"{OUT}/{d}.csv") for d in ("ves", "pla") if os.path.exists(f"{OUT}/{d}.csv")]); D["q"] = D.mask_id.map(Q)
    out = ["# E15: reference quality against the number of training volumes (given masks one at a time, truth = vote, held-out half)", "", "| object | training volumes | order (95%) | spot |", "|---|---|---|---|"]
    for (ds, n), g in D.groupby(["ds", "n"]):
        per = g.groupby("case").apply(lambda d: d.ref.rank().corr(d.q.rank()), include_groups=False).to_numpy(); rng = np.random.default_rng(0)
        b = [np.nanmean(per[rng.integers(0, len(per), len(per))]) for _ in range(1000)]; bad = (g.q < g.q.quantile(.25)).to_numpy()
        out.append(f"| {ds} | {n} | {np.nanmean(per):.2f} ({np.nanquantile(b, .025):.2f} to {np.nanquantile(b, .975):.2f}) | {E.auroc(g.ref.to_numpy(), bad):.2f} |")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e15.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    report() if sys.argv[1] == "report" else main(sys.argv[1])
