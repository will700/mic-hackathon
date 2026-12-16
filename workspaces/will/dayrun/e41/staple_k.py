# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs", "scikit-image", "scikit-learn", "onnxruntime"]
# ///
"""E41b: judge v6 orders 5 or more binary 3D masks by LOO-STAPLE (expected Dice), 3-4 by median Dice. E41 showed v6 at exactly 5 given vesicle masks
ordering at 0.13 against the reference 0.60. Is STAPLE the cause, and does it hold at 6, 7, all masks? Scores from v6's own _staple_active_loo (imported
unchanged): exp_dice (what v6 uses from 5) and med_dice (what it uses for 3-4), plus the reference (e3sub_ens1_dice, cross-half).
  given (loop + sealed): k = 5 only (the leave-out vote needs >= 3 masks left); truth = Dice with the vote of the left-out given masks.
  labelled: k = 5, 6, 7, all; truth = real label (looked at again; 5 vesicle volumes, 2 placenta).
  own: k = 5, 7, 9, 11 of our 11 models; truth = Dice with the vote of all given masks.
usage (repo root): uv run workspaces/will/dayrun/e41/staple_k.py run vesicle|placenta K/N ; ... report"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "../e22")); sys.path.insert(0, os.path.join(REPO, "workspaces/yoel/judge-audit"))
OUT = os.path.join(REPO, "data/_work/dayrun/e41b")


def dice(a, b): return float(2 * (a & b).sum() / max(a.sum() + b.sum(), 1))


def run_case(c, ds):
    f = f"{OUT}/{c}.json"
    if os.path.exists(f): return
    import evaluate as E, accept_real as A
    from judge_v6 import _staple_active_loo
    X = E.load_checks()["e3sub_ens1_dice"]; Q = E.truth_table().set_index("mask_id")
    img, given, own, part, gt = A.load(c, ds); gk = sorted(given); ok = sorted(own); rng = np.random.default_rng(int.from_bytes(c.encode(), "little") % 2**32 + 41)
    Sg = np.sum([given[k] for k in gk], 0).astype(np.int16); sets = []
    if part == "labelled":
        for k in range(5, len(gk) + 1):
            for _ in range(1 if k == len(gk) else 8): sets.append(("labelled", list(rng.choice(gk, k, replace=False))))
    else:
        if len(gk) - 5 >= 3:
            for _ in range(8): sets.append(("given", list(rng.choice(gk, 5, replace=False))))
        for k in (5, 7, 9, 11):
            if k <= len(ok):
                for _ in range(1 if k == len(ok) else 8): sets.append(("own", list(rng.choice(ok, k, replace=False))))
    rows = []
    for kind, ids in sets:
        if kind == "given":
            v = (Sg - np.sum([given[i] for i in ids], 0)) * 2 > (len(gk) - len(ids)); t = [dice(given[i], v) for i in ids]
        elif kind == "labelled": t = [dice(given[i], gt) for i in ids]
        else: t = [float(Q.quality[i]) for i in ids]
        exp, med, _ = _staple_active_loo([given[i] if i in given else own[i] for i in ids])
        rows.append(dict(kind=kind, k=len(ids), truth=t, staple=[float(x) for x in exp], median=[float(x) for x in med], ref=[float(X.get(i, np.nan)) for i in ids]))
    os.makedirs(OUT, exist_ok=True); json.dump(dict(case=c, ds=ds, part=part, n_given=len(gk), rows=rows), open(f, "w")); print(c, len(rows), flush=True)


def report():
    from scipy.stats import spearmanr
    R = []
    for f in glob.glob(f"{OUT}/*.json"):
        d = json.load(open(f))
        for r in d["rows"]:
            t = np.array(r["truth"])
            for name in ("staple", "median", "ref", "avg"):
                s = np.array(r[name]) if name != "avg" else pd.Series(r["ref"]).rank().values + pd.Series(r["median"]).rank().values
                if np.isnan(s).any(): continue
                s2 = s + 1e-9 * np.arange(len(s))
                R.append(dict(ds=d["ds"], case=d["case"], kind=r["kind"], k=r["k"], rule=name, rho=spearmanr(s2, t)[0],
                              best=t[np.argmax(s2)] >= t.max() - 1e-12, lost=t.max() - t[np.argmax(s2)]))
    R = pd.DataFrame(R); rng = np.random.default_rng(0)
    out = ["# E41b: LOO-STAPLE (judge v6 from 5 masks) against median Dice and the reference", "",
           "staple = v6 as it is for 5+ binary masks; median = v6's own 3-4 mask score; ref = the cross-half reference; avg = average of the ref and median ranks (Fred's rule). Order = Spearman inside a draw, averaged per volume.", ""]
    for (ds, kind), D in R.groupby(["ds", "kind"]):
        out += [f"## {ds}, {kind} masks: {D.case.nunique()} volumes", "", "| masks | rule | order | first is the best | Dice lost |", "|---|---|---|---|---|"]
        for (k, rule), g in D.groupby(["k", "rule"]):
            v = g.groupby("case")[["rho", "best", "lost"]].mean()
            out.append(f"| {k} | {rule} | {v.rho.mean():.2f} | {v.best.mean():.0%} | {v.lost.mean():.3f} |")
        out += ["", "Order, difference from staple (95% interval from redrawing volumes):", ""]
        for k, g in D.groupby("k"):
            p = g.groupby(["case", "rule"]).rho.mean().unstack()
            for rule in ("median", "ref", "avg"):
                if rule not in p: continue
                d = (p[rule] - p["staple"]).dropna().values
                if len(d) == 0 or np.isnan(d).all(): continue
                bs = [rng.choice(d, len(d)).mean() for _ in range(2000)]
                out.append(f"- {k} masks, {rule}: {d.mean():+.2f} ({np.percentile(bs, 2.5):+.2f} to {np.percentile(bs, 97.5):+.2f})")
        out.append("")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e41b.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        sys.path.insert(0, os.path.join(HERE, "../e1")); from sam_checks import cases
        cs = cases(sys.argv[2]); k, n = map(int, sys.argv[3].split("/"))
        for c in cs[k::n]: run_case(c, sys.argv[2])
    else: report()
