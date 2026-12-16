# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E36: with 2 to 5 given 3D masks, which check orders them: agreement inside the subset, each mask's own score (Dice with the cross-half reference,
e3sub_ens1_dice; never trained on the volume), or the average of the two ranks? Truth = Dice with the majority of the given masks NOT in the subset
(at least 3 of them), so the truth never contains the masks being ranked. Loop + sealed volumes (labelled ones not used). Up to 30 random subsets per k per
volume (seeded). Vesicles full size, placenta 2x down (as the judge measures it).
usage (repo root): uv run workspaces/will/dayrun/e36/small_sets.py run [WORKERS] ; ... report -> e36/report_e36.md (cache data/_work/dayrun/e36/)"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "../e1"))
import evaluate as E  # noqa: E402
OUT = f"{E.DW}/e36"; KS = (2, 3, 4, 5)


def dice(a, b): return float(2 * (a & b).sum() / max(a.sum() + b.sum(), 1))


def one(args):
    c, ds = args; f = f"{OUT}/{c}.json"
    if os.path.exists(f): return
    from sam_checks import volume
    img, M = volume(c, ds); ks = [k for k, (s, m) in M.items() if s == "given"]; ms = {k: M[k][1] > 0 for k in ks}; n = len(ks)
    P = {}
    for i in range(n):
        for j in range(i + 1, n): P[(i, j)] = P[(j, i)] = dice(ms[ks[i]], ms[ks[j]])
    S = np.sum([ms[k] for k in ks], 0).astype(np.int16); rng = np.random.default_rng(int.from_bytes(c.encode(), "little") % 2**32); rows = []
    for k in KS:
        if n - k < 3: continue
        seen = set()
        for _ in range(60):
            sub = tuple(sorted(rng.choice(n, k, replace=False)))
            if sub in seen: continue
            seen.add(sub)
            if len(seen) > 30: break
            rest = n - k; vote = (S - np.sum([ms[ks[i]] for i in sub], 0)) * 2 > rest
            rows.append(dict(k=k, ids=[ks[i] for i in sub], truth=[dice(ms[ks[i]], vote) for i in sub],
                             agree=[float(np.median([P[(i, j)] for j in sub if j != i])) for i in sub]))
    os.makedirs(OUT, exist_ok=True); json.dump(dict(case=c, ds=ds, rows=rows), open(f, "w")); print(c, len(rows), flush=True)


def report():
    import glob
    from scipy.stats import spearmanr
    X = E.load_checks()["e3sub_ens1_dice"]; R = []
    for f in glob.glob(f"{OUT}/*.json"):
        d = json.load(open(f))
        for r in d["rows"]:
            own = np.array([X.get(m, np.nan) for m in r["ids"]]); ag = np.array(r["agree"]); t = np.array(r["truth"])
            if np.isnan(own).any(): continue
            avg = pd.Series(own).rank().values + pd.Series(ag).rank().values
            for name, s in (("agreement", ag), ("own score (reference)", own), ("average of ranks", avg)):
                s2 = s + 1e-9 * np.arange(len(s))
                R.append(dict(ds=d["ds"], case=d["case"], k=r["k"], check=name, rho=spearmanr(s2, t)[0] if r["k"] > 2 else np.nan,
                              best=t[np.argmax(s2)] >= t.max() - 1e-12, lost=t.max() - t[np.argmax(s2)]))
    R = pd.DataFrame(R); out = ["# E36: ordering 2 to 5 given 3D masks (truth = vote of the given masks left out; loop + sealed volumes)", ""]
    for ds, D in R.groupby("ds"):
        out += [f"## {ds}: {D.case.nunique()} volumes", "", "| masks | check | order (Spearman) | first is the best | Dice lost by the first |", "|---|---|---|---|---|"]
        for (k, chk), g in D.groupby(["k", "check"]):
            v = g.groupby("case")[["rho", "best", "lost"]].mean(); rng = np.random.default_rng(0)
            bs = [v.iloc[rng.integers(0, len(v), len(v))].best.mean() for _ in range(1000)]
            out.append(f"| {k} | {chk} | {v.rho.mean():.2f} | {v.best.mean():.0%} ({np.quantile(bs, .025):.0%} to {np.quantile(bs, .975):.0%}) | {v.lost.mean():.3f} |")
        out.append("")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e36.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        from sam_checks import cases
        from multiprocessing import Pool
        Q = E.truth_table(); jobs = [(c, ds) for ds in ("vesicle", "placenta") for c in cases(ds) if Q[Q.case == c].part.iloc[0] in ("loop", "sealed")]
        with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 8) as p: list(p.imap_unordered(one, jobs))
    else: report()
