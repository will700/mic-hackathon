# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas"]
# ///
"""E14 (second and last try on the reference): E13 found it too kind to masks that are too thick. Does a stricter reference (probability threshold
0.6, 0.7 or 0.8 instead of 0.5: a thinner reference mask) order and spot better? Threshold chosen inside volume folds.

usage: uv run threshold.py WORKERS vesicle|placenta  -> data/_work/dayrun/e14/{case}.json ;  uv run threshold.py report -> e14/report_e14.md
Reference = u2d_s0 trained on the other half (its saved probabilities, t1/masks/*__u2d_s0__h*.npz). Given masks, loop and sealed volumes, truth = vote.
"""
import glob, json, os, sys, zlib
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "../e1")); sys.path.insert(0, os.path.join(HERE, ".."))
OUT = os.path.join(REPO, "data/_work/dayrun/e14"); TH = [0.5, 0.6, 0.7, 0.8]


def run(args):
    ds, c = args
    from sam_checks import volume, W
    out = f"{OUT}/{c}.json"
    if os.path.exists(out): return c, "cached"
    T1 = json.load(open(f"{W}/t1/split.json")); info = T1[c]
    if info["part"] not in ("loop", "sealed"): return c, "skipped"
    h = 1 - info["half"] if info["part"] == "loop" else 0
    p = np.load(f"{W}/t1/masks/{c}__u2d_s0__h{h}.npz")["prob"].astype(np.float32) / 255
    img, masks = volume(c, ds); res = {}
    for k, (s, m) in masks.items():
        if s != "given": continue
        m = m > 0; res[k] = {}
        for t in TH:
            r = p >= t; res[k][f"t{int(t * 10)}"] = float(2 * (m & r).sum() / max(m.sum() + r.sum(), 1))
    os.makedirs(OUT, exist_ok=True); json.dump(dict(case=c, masks=res), open(out, "w")); return c, "ok"


def report():
    import pandas as pd, evaluate as E
    Q = E.truth_table().set_index("mask_id"); rows = []
    for f in glob.glob(f"{OUT}/*.json"):
        d = json.load(open(f))
        for k, v in d["masks"].items(): rows.append(dict(case=d["case"], mask_id=k, ds=Q.loc[k, "dataset"], q=Q.loc[k, "quality"], **v))
    D = pd.DataFrame(rows); cols = [f"t{int(t * 10)}" for t in TH]; out = ["# E14: a stricter reference (threshold chosen inside volume folds; given masks, truth = vote)", ""]
    order = lambda d, c: np.nanmean([g[c].rank().corr(g.q.rank()) for _, g in d.groupby("case")])
    for ds, g in D.groupby("ds"):
        g = g.copy(); g["fold"] = [zlib.crc32(c.encode()) % 5 for c in g.case]; cut = g.q.quantile(.25); bad = g.q < cut
        out += [f"## {ds} ({g.case.nunique()} volumes)", "", "| threshold | order | spot |", "|---|---|---|"]
        for c in cols: out.append(f"| {c[1]}/10 | {order(g, c):.3f} | {E.auroc(g[c].to_numpy(), bad.to_numpy()):.3f} |")
        held = []
        for f in range(5):
            tr, te = g[g.fold != f], g[g.fold == f]; best = max(cols, key=lambda c: order(tr, c)); held.append(te.assign(v=te[best], chosen=best))
        H = pd.concat(held); per = H.groupby("case").apply(lambda d: (d.v.rank().corr(d.q.rank()) - d.t5.rank().corr(d.q.rank())), include_groups=False).to_numpy()
        rng = np.random.default_rng(0); b = [np.nanmean(per[rng.integers(0, len(per), len(per))]) for _ in range(1000)]
        out += ["", f"- chosen in folds (by order): {H.groupby('fold').chosen.first().tolist()}; held-out order minus 0.5: {np.nanmean(per):+.3f} ({np.nanquantile(b, .025):+.3f} to {np.nanquantile(b, .975):+.3f})", ""]
    txt = "\n".join(out); open(os.path.join(HERE, "report_e14.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    if sys.argv[1] == "report": report(); sys.exit()
    from sam_checks import cases
    n, ds = int(sys.argv[1]), sys.argv[2]
    with Pool(n) as p:
        for c, s in p.imap_unordered(run, [(ds, c) for c in cases(ds)]): print(c, s, flush=True)
