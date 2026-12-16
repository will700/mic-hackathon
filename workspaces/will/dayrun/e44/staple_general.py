# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs", "scikit-image", "scikit-learn", "onnxruntime"]
# ///
"""E44: judge_general (the app's judge for any other object) orders 5 or more binary masks by LOO-STAPLE, 3-4 by median overlap (judge_v6._staple_active_loo,
imported unchanged). E41b found STAPLE weak on given vesicle masks at 5 and on given placenta masks at every size, but strong on our own models' masks.
Here: SynapseNet vesicles with REAL labels (not a vote), masks from our 11 own models per volume (none trained on the volume it scores; overnight t1).
Draws per volume (seeded): 8 subsets of k = 3, 4, 5, 6, 7, 9 masks, and all 11. Rules: staple (v6/general from 5), median overlap (v6/general for 3-4).
Truth: each mask's Dice with the real label (E.truth_table).
usage (repo root): uv run workspaces/will/dayrun/e44/staple_general.py run K/N ; ... report"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "../e1")); sys.path.insert(0, os.path.join(REPO, "workspaces/yoel/judge-audit"))
OUT = os.path.join(REPO, "data/_work/dayrun/e44")


def run_case(c, Q):
    f = f"{OUT}/{c}.json"
    if os.path.exists(f): return
    from sam_checks import volume
    from judge_v6 import _staple_active_loo
    _, masks = volume(c, "synapse")
    ok = sorted(k for k, (s, m) in masks.items() if s == "track1" and k in Q.index)
    if len(ok) < 5: print(c, "skip", len(ok)); return
    M = {k: masks[k][1] > 0 for k in ok}; rng = np.random.default_rng(int.from_bytes(c.encode(), "little") % 2**32 + 44); rows = []
    for k in (3, 4, 5, 6, 7, 9, len(ok)):
        if k > len(ok): continue
        for _ in range(1 if k == len(ok) else 8):
            ids = list(rng.choice(ok, k, replace=False))
            exp, med, _ = _staple_active_loo([M[i] for i in ids])
            rows.append(dict(k=k, n_all=len(ok), truth=[float(Q.quality[i]) for i in ids], staple=[float(x) for x in exp], median=[float(x) for x in med]))
    os.makedirs(OUT, exist_ok=True); json.dump(dict(case=c, rows=rows), open(f, "w")); print(c, len(rows), flush=True)


def report():
    from scipy.stats import spearmanr
    R = []
    for f in glob.glob(f"{OUT}/*.json"):
        d = json.load(open(f))
        for r in d["rows"]:
            t = np.array(r["truth"]); k = "all" if r["k"] == r["n_all"] else r["k"]
            for name in ("staple", "median"):
                s = np.array(r[name]) + 1e-9 * np.arange(len(t))
                R.append(dict(case=d["case"], k=k, rule=name, rho=spearmanr(s, t)[0], best=t[np.argmax(s)] >= t.max() - 1e-12, lost=t.max() - t[np.argmax(s)]))
    R = pd.DataFrame(R); rng = np.random.default_rng(0)
    out = ["# E44: STAPLE (judge_general from 5 masks) against median overlap, SynapseNet with real labels, our own models' masks", "",
           f"{R.case.nunique()} volumes. Order = Spearman inside a draw, averaged per volume; interval from redrawing volumes.", "",
           "| masks | staple order | median order | difference (median - staple) | first is best: staple / median | Dice lost: staple / median |", "|---|---|---|---|---|---|"]
    for k, g in R.groupby(R.k.astype(str), sort=False):
        p = g.groupby(["case", "rule"])[["rho", "best", "lost"]].mean().unstack()
        d = (p.rho["median"] - p.rho["staple"]).dropna().values
        bs = [rng.choice(d, len(d)).mean() for _ in range(2000)]
        out.append(f"| {k} | {p.rho['staple'].mean():.2f} | {p.rho['median'].mean():.2f} | {d.mean():+.2f} ({np.percentile(bs, 2.5):+.2f} to {np.percentile(bs, 97.5):+.2f}) | "
                   f"{p.best['staple'].mean():.0%} / {p.best['median'].mean():.0%} | {p.lost['staple'].mean():.3f} / {p.lost['median'].mean():.3f} |")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e44_tables.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        import evaluate as E
        from sam_checks import cases
        Q = E.truth_table().set_index("mask_id"); cs = cases("synapse"); k, n = map(int, sys.argv[2].split("/"))
        for c in cs[k::n]: run_case(c, Q)
    else: report()
