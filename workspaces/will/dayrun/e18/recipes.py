# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas"]
# ///
"""E18: which single overnight recipe makes the best reference for one given 3D mask? Dice of each given mask with each of the 11 recipes' masks (trained on the
other half), order inside a volume against the vote; recipe chosen on 4 volume folds, scored on the 5th, against u2d_s0 (the app's).
usage: uv run recipes.py WORKERS vesicle|placenta  -> data/_work/dayrun/e18/{case}.json ; uv run recipes.py report -> e18/report_e18.md"""
import glob, json, os, sys, zlib
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "../e1")); sys.path.insert(0, os.path.join(HERE, ".."))
OUT = os.path.join(REPO, "data/_work/dayrun/e18")


def run(a):
    ds, c = a
    from sam_checks import volume, W
    T1 = json.load(open(f"{W}/t1/split.json"))
    if T1[c]["part"] not in ("loop", "sealed") or os.path.exists(f"{OUT}/{c}.json"): return c
    _, M = volume(c, ds); G = {k: m > 0 for k, (s, m) in M.items() if s == "given"}; O = {k.split("/")[1]: m > 0 for k, (s, m) in M.items() if s == "track1"}
    d = lambda a, b: float(2 * (a & b).sum() / max(a.sum() + b.sum(), 1))
    os.makedirs(OUT, exist_ok=True); json.dump(dict(case=c, ds=ds, masks={k: {r: d(m, o) for r, o in O.items()} for k, m in G.items()}), open(f"{OUT}/{c}.json", "w")); return c


def report():
    import pandas as pd, evaluate as E
    Q = E.truth_table().set_index("mask_id").quality; rows = []
    for f in glob.glob(f"{OUT}/*.json"):
        j = json.load(open(f)); rows += [dict(case=j["case"], ds=j["ds"], mask_id=k, q=Q[k], **v) for k, v in j["masks"].items()]
    D = pd.DataFrame(rows); R = [c for c in D.columns if c.startswith("u")]; out = ["# E18: which single recipe as the reference? (order inside a volume, given masks, truth = vote)", ""]
    order = lambda d, c: np.nanmean([g[c].rank().corr(g.q.rank()) for _, g in d.groupby("case")])
    for ds, g in D.groupby("ds"):
        g = g.copy(); g["fold"] = [zlib.crc32(c.encode()) % 5 for c in g.case]
        out += [f"## {ds} ({g.case.nunique()} volumes)", "", " | ".join(f"{r} {order(g, r):.2f}" for r in sorted(R, key=lambda r: -order(g, r)))]
        per, ch = [], []
        for f in range(5):
            tr, te = g[g.fold != f], g[g.fold == f]; b = max(R, key=lambda r: order(tr, r)); ch.append(b)
            per += [x.loc[:, b].rank().corr(x.q.rank()) - x.u2d_s0.rank().corr(x.q.rank()) for _, x in te.groupby("case")]
        per = np.array(per); rng = np.random.default_rng(0); bs = [np.nanmean(per[rng.integers(0, len(per), len(per))]) for _ in range(1000)]
        out += ["", f"- chosen in folds: {ch}; held-out minus u2d_s0: {np.nanmean(per):+.3f} ({np.nanquantile(bs, .025):+.3f} to {np.nanquantile(bs, .975):+.3f})", ""]
    txt = "\n".join(out); open(os.path.join(HERE, "report_e18.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    if sys.argv[1] == "report": report(); sys.exit()
    from sam_checks import cases
    n, ds = int(sys.argv[1]), sys.argv[2]
    with Pool(n) as p: list(p.imap_unordered(run, [(ds, c) for c in cases(ds)]))
