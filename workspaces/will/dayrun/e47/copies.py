# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs", "scikit-image", "scikit-learn"]
# ///
"""E47: a lab sends the same mask twice (or three times). Does judge v6's vesicle order (LOO-STAPLE from 5 masks, median overlap for 3-4) lift the copied
mask, and can a bad mask reach first place that way? And does judging each exact copy once (E40's fix) undo it?
Per vesicle volume (47; given masks, 8 each): for every given mask i, the 8 masks plus 1 or 2 exact copies of i. Scores from judge_v6._staple_active_loo
(imported unchanged): staple, median. Truth: each given mask's leave-one-out Dice (data/_work/dayrun/e22fix/loo.json); bad = below the 25% quantile (E22 line).
Also the same with our 11 own models' masks (truth = Dice with the vote of all given masks), copying each own mask once.
usage (repo root): uv run workspaces/will/dayrun/e47/copies.py run K/N ; ... report"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "../e1")); sys.path.insert(0, os.path.join(REPO, "workspaces/yoel/judge-audit"))
OUT = os.path.join(REPO, "data/_work/dayrun/e47")


def run_case(c, L, Q):
    f = f"{OUT}/{c}.json"
    if os.path.exists(f): return
    from sam_checks import volume
    from judge_v6 import _staple_active_loo
    _, M = volume(c, "vesicle")
    g = {k: m > 0 for k, (s, m) in M.items() if s == "given"}; o = {k: m > 0 for k, (s, m) in M.items() if s == "track1"}
    rows = []
    for kind, pool in (("given", g), ("own", o)):
        ks = sorted(pool)
        if len(ks) < 5: continue
        truth = [float(L.loo[k]) if kind == "given" else float(Q.quality[k]) for k in ks]
        base = _staple_active_loo([pool[k] for k in ks])
        rows.append(dict(kind=kind, copied=None, copies=0, ids=ks, truth=truth, staple=list(map(float, base[0])), median=list(map(float, base[1]))))
        for i, k in enumerate(ks):
            for n in ((1, 2) if kind == "given" else (1,)):
                exp, med, _ = _staple_active_loo([pool[x] for x in ks] + [pool[k]] * n)
                rows.append(dict(kind=kind, copied=i, copies=n, ids=ks, truth=truth, staple=list(map(float, exp[:len(ks)])), median=list(map(float, med[:len(ks)]))))
    os.makedirs(OUT, exist_ok=True); json.dump(dict(case=c, rows=rows), open(f, "w")); print(c, len(rows), flush=True)


def report():
    L = pd.DataFrame(json.load(open(f"{REPO}/data/_work/dayrun/e22fix/loo.json"))).T
    line = float(L[L.ds == "vesicle"].loo.astype(float).quantile(.25))
    R = []
    for f in glob.glob(f"{OUT}/*.json"):
        d = json.load(open(f)); base = {r["kind"]: r for r in d["rows"] if r["copies"] == 0}
        for r in d["rows"]:
            if r["copies"] == 0: continue
            b = base[r["kind"]]; t = np.array(r["truth"]); i = r["copied"]
            bad_line = line if r["kind"] == "given" else np.quantile(t, .25)
            for rule in ("staple", "median"):
                s0 = np.array(b[rule]); s1 = np.array(r[rule])
                rank0 = int((s0 > s0[i]).sum()) + 1; rank1 = int((s1 > s1[i]).sum()) + 1
                R.append(dict(case=d["case"], kind=r["kind"], copies=r["copies"], rule=rule, bad=t[i] < bad_line, rank0=rank0, rank1=rank1,
                              first0=rank0 == 1, first1=rank1 == 1))
    R = pd.DataFrame(R)
    out = ["# E47: what an exact copy of one mask does to judge v6's vesicle order", "",
           f"Bad = leave-one-out Dice below {line:.3f} (given) or in the volume's worst quarter by truth (own masks). Ranks among the original masks; 1 = first.", "",
           "| masks | copies | rule | copied mask | cases | mean rank before -> after | first before -> after |", "|---|---|---|---|---|---|---|"]
    for (kind, n, rule, bad), g in R.groupby(["kind", "copies", "rule", "bad"]):
        out.append(f"| {kind} | {n} | {rule} | {'bad' if bad else 'not bad'} | {len(g)} | {g.rank0.mean():.2f} -> {g.rank1.mean():.2f} | {g.first0.mean():.0%} -> {g.first1.mean():.0%} |")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e47_tables.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        import evaluate as E
        from sam_checks import cases
        L = pd.DataFrame(json.load(open(f"{REPO}/data/_work/dayrun/e22fix/loo.json"))).T; Q = E.truth_table().set_index("mask_id")
        cs = [c for c in cases("vesicle")]; k, n = map(int, sys.argv[2].split("/"))
        for c in cs[k::n]: run_case(c, L, Q)
    else: report()
