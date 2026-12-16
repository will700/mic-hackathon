# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs", "scikit-image", "scikit-learn", "onnxruntime"]
# ///
"""E41 (test queue, Fred's 2-to-5 mask rule on judge v6): with 3 to 5 3D masks, does ordering by the reference (own score), or by the average of the
reference and median-agreement ranks, beat judge v6 as it is (workspaces/yoel/judge-audit/judge_v6.py, imported unchanged: median Dice for 3-4 vesicle masks,
LOO-STAPLE from 5, image-coupled vote for placenta)? Draws per volume (seeded): 8 subsets of k = 3, 4, 5 masks.
  given (loop + sealed): truth = Dice with the vote of the given masks left out (at least 3);
  labelled: given masks, truth = real label (looked at again);
  own: our 11 models' masks, truth = vote Dice of all given masks (E22 setting; own masks are not in the vote).
Reference = e3sub_ens1_dice (cross-half model, never trained on the volume). Full-size inputs as the app reads them.
usage (repo root): uv run workspaces/will/dayrun/e41/v6_small.py run vesicle|placenta K/N ; ... report -> e41/report_e41.md (cache data/_work/dayrun/e41/)"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "../e22")); sys.path.insert(0, os.path.join(REPO, "workspaces/yoel/judge-audit"))
OUT = os.path.join(REPO, "data/_work/dayrun/e41")


def dice(a, b): return float(2 * (a & b).sum() / max(a.sum() + b.sum(), 1))


def run_case(c, ds):
    f = f"{OUT}/{c}.json"
    if os.path.exists(f): return
    import evaluate as E, accept_real as A
    from judge_v6 import judge_v6
    X = E.load_checks()["e3sub_ens1_dice"]; Q = E.truth_table().set_index("mask_id")
    img, given, own, part, gt = A.load(c, ds); gk = sorted(given); ok = sorted(own); rng = np.random.default_rng(int.from_bytes(c.encode(), "little") % 2**32)
    half = (lambda m: m[::2, ::2, ::2]) if ds == "placenta" else (lambda m: m)
    H = {k: half(m) for k, m in {**given, **own}.items()}; Sg = np.sum([H[k] for k in gk], 0).astype(np.int16); rows = []
    sets = []
    for k in (3, 4, 5):
        for _ in range(8):
            if part == "labelled": sets.append(("labelled", list(rng.choice(gk, k, replace=False))))
            elif len(gk) - k >= 3: sets.append(("given", list(rng.choice(gk, k, replace=False))))
            sets.append(("own", list(rng.choice(ok, k, replace=False))))
    for kind, ids in sets:
        if kind == "own" and part == "labelled": continue
        if kind == "given":
            v = (Sg - np.sum([H[i] for i in ids], 0)) * 2 > (len(gk) - len(ids)); t = [dice(H[i], v) for i in ids]
        elif kind == "labelled": t = [dice(given[i], gt) for i in ids]
        else: t = [float(Q.quality[i]) for i in ids]
        out = judge_v6(img, [given[i] if i in given else own[i] for i in ids], ds); v6 = [r["rank_score"] for r in out["masks"]]
        ag = [float(np.median([dice(H[a], H[b]) for b in ids if b != a])) for a in ids]
        rows.append(dict(kind=kind, k=len(ids), truth=t, v6=v6, ref=[float(X.get(i, np.nan)) for i in ids], agree=ag))
    os.makedirs(OUT, exist_ok=True); json.dump(dict(case=c, ds=ds, part=part, rows=rows), open(f, "w")); print(c, len(rows), flush=True)


def report():
    from scipy.stats import spearmanr
    R = []
    for f in glob.glob(f"{OUT}/*.json"):
        d = json.load(open(f))
        for r in d["rows"]:
            t = np.array(r["truth"]); ref = np.array(r["ref"]); ag = np.array(r["agree"]); v6 = np.array(r["v6"])
            if np.isnan(ref).any(): continue
            avg = pd.Series(ref).rank().values + pd.Series(ag).rank().values
            for name, s in (("v6 as it is", v6), ("reference", ref), ("average of reference and agreement ranks", avg)):
                s2 = s + 1e-9 * np.arange(len(s)); R.append(dict(ds=d["ds"], case=d["case"], kind=r["kind"], k=r["k"], rule=name, rho=spearmanr(s2, t)[0],
                                                             best=t[np.argmax(s2)] >= t.max() - 1e-12, lost=t.max() - t[np.argmax(s2)]))
    R = pd.DataFrame(R); out = ["# E41: judge v6 against Fred's rule with 3 to 5 3D masks", ""]
    for (ds, kind), D in R.groupby(["ds", "kind"]):
        out += [f"## {ds}, {kind} masks: {D.case.nunique()} volumes", "", "| masks | rule | order | first is the best | Dice lost |", "|---|---|---|---|---|"]
        for (k, rule), g in D.groupby(["k", "rule"]):
            v = g.groupby("case")[["rho", "best", "lost"]].mean()
            out.append(f"| {k} | {rule} | {v.rho.mean():.2f} | {v.best.mean():.0%} | {v.lost.mean():.3f} |")
        out += ["", "Difference from v6 as it is, order (95% interval from redrawing volumes):", ""]
        rng = np.random.default_rng(0)
        for k, g in D.groupby("k"):
            p = g.groupby(["case", "rule"]).rho.mean().unstack()
            for rule in ("reference", "average of reference and agreement ranks"):
                d = (p[rule] - p["v6 as it is"]).values
                bs = [rng.choice(d, len(d)).mean() for _ in range(2000)]
                out.append(f"- {k} masks, {rule}: {d.mean():+.2f} ({np.percentile(bs, 2.5):+.2f} to {np.percentile(bs, 97.5):+.2f})")
        out.append("")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e41_tables.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        sys.path.insert(0, os.path.join(HERE, "../e1")); from sam_checks import cases
        cs = cases(sys.argv[2]); k, n = map(int, sys.argv[3].split("/"))
        for c in cs[k::n]: run_case(c, sys.argv[2])
    else: report()
