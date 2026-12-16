# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs", "scikit-image", "scikit-learn"]
# ///
"""E54: judge v6 (113ece8b) orders 3-5 distinct vesicle masks by the average of reference and median-overlap ranks, and 6+ by LOO-STAPLE. E41b showed
STAPLE collapses at 5 GIVEN masks (0.19). Does it also at 6 and 7, just past the new switch? E41b could not test 6-7 given masks (its truth needed 3
masks left out); here truth = each given mask's fixed leave-one-out Dice (vote of the 7 other given masks; e22fix/loo.json). 42 loop + sealed vesicle
volumes, 8 seeded draws of 5, 6, 7 masks and all 8. Rules: staple, median overlap, average of ranks (cross-half reference e3sub_ens1_dice + median).
usage (repo root): uv run workspaces/will/dayrun/e54/boundary.py run K/N ; ... report"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "../e1")); sys.path.insert(0, os.path.join(REPO, "workspaces/yoel/judge-audit"))
OUT = os.path.join(REPO, "data/_work/dayrun/e54")


def run_case(c, L, X):
    f = f"{OUT}/{c}.json"
    if os.path.exists(f): return
    from sam_checks import volume
    from judge_v6 import _staple_active_loo
    _, M = volume(c, "vesicle"); g = {k: m > 0 for k, (s, m) in M.items() if s == "given"}; gk = sorted(g)
    rng = np.random.default_rng(int.from_bytes(c.encode(), "little") % 2**32 + 54); rows = []
    for k in (5, 6, 7, len(gk)):
        for _ in range(1 if k == len(gk) else 8):
            ids = list(rng.choice(gk, k, replace=False)); exp, med, _ = _staple_active_loo([g[i] for i in ids])
            rows.append(dict(k=k, n=len(gk), truth=[float(L.loo[i]) for i in ids], staple=list(map(float, exp)), median=list(map(float, med)), ref=[float(X.get(i, np.nan)) for i in ids]))
    os.makedirs(OUT, exist_ok=True); json.dump(dict(case=c, rows=rows), open(f, "w")); print(c, flush=True)


def report():
    from scipy.stats import spearmanr
    R = []
    for f in glob.glob(f"{OUT}/*.json"):
        d = json.load(open(f))
        for r in d["rows"]:
            t = np.array(r["truth"]); k = "all 8" if r["k"] == r["n"] else str(r["k"])
            if np.isnan(r["ref"]).any(): continue
            avg = pd.Series(r["ref"]).rank().values + pd.Series(r["median"]).rank().values
            for name, s in (("staple", np.array(r["staple"])), ("median", np.array(r["median"])), ("average of ranks", avg)):
                s = s + 1e-9 * np.arange(len(t))[::-1]
                R.append(dict(case=d["case"], k=k, rule=name, rho=spearmanr(s, t)[0], best=t[np.argmax(s)] >= t.max() - 1e-12))
    R = pd.DataFrame(R); rng = np.random.default_rng(0)
    out = ["# E54 tables: given vesicle masks at and past v6's switch to STAPLE (truth = fixed leave-one-out Dice)", "", f"{R.case.nunique()} volumes.", "",
           "| masks | staple | median | average of ranks | average minus staple (95% interval) | first is best: staple / median / average |", "|---|---|---|---|---|---|"]
    for k, g in R.groupby("k", sort=True):
        p = g.groupby(["case", "rule"])[["rho", "best"]].mean().unstack()
        d = (p.rho["average of ranks"] - p.rho["staple"]).values; bs = [rng.choice(d, len(d)).mean() for _ in range(2000)]
        out.append(f"| {k} | {p.rho['staple'].mean():.2f} | {p.rho['median'].mean():.2f} | {p.rho['average of ranks'].mean():.2f} | {d.mean():+.2f} ({np.percentile(bs, 2.5):+.2f} to {np.percentile(bs, 97.5):+.2f}) | "
                   f"{p.best['staple'].mean():.0%} / {p.best['median'].mean():.0%} / {p.best['average of ranks'].mean():.0%} |")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e54_tables.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        import evaluate as E
        from sam_checks import cases
        L = pd.DataFrame(json.load(open(f"{REPO}/data/_work/dayrun/e22fix/loo.json"))).T; X = E.load_checks()["e3sub_ens1_dice"]
        T1 = json.load(open(f"{REPO}/data/_work/overnight/t1/split.json"))
        cs = [c for c in cases("vesicle") if T1[c]["part"] in ("loop", "sealed")]; k, n = map(int, sys.argv[2].split("/"))
        for c in cs[k::n]: run_case(c, L, X)
    else: report()
