# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs", "scikit-image", "scikit-learn", "onnxruntime"]
# ///
"""E53: the drop-in reference/judge_v6_fixes.py against judge_v6 itself, end to end with the weights the app ships (@loop references: trained on the
loop volumes only, so sealed and labelled volumes are fair). Draws: E41's own seeded draws of 3, 4, 5 given masks (replayed by e46/accept_small.draw_ids),
on sealed volumes (truth = each mask's leave-one-out Dice) and labelled volumes (truth = real label). Also a copy check: all given masks plus one
exact copy of each in turn: the fixes' order of the originals must equal its order without the copy.
The reference is computed once per volume (memoised); the copy check runs only with COPIES=1.
usage (repo root): MASKCHECK_MODELS=data/_work/dayrun/reference uv run workspaces/will/dayrun/e53/validate.py run vesicle|placenta K/N ; ... report"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
for p in ("..", "../e22", "../e1", "../reference"): sys.path.insert(0, os.path.join(HERE, p))
OUT = os.path.join(REPO, "data/_work/dayrun/e53"); W = os.path.join(REPO, "data/_work/overnight")


def dice(a, b): return float(2 * (a & b).sum() / max(a.sum() + b.sum(), 1))


def run_case(c, ds):
    f = f"{OUT}/{ds}_{c}.json"
    if os.path.exists(f): return
    import accept_real as A
    from judge_v6_fixes import judge_v6_fixes, J
    sys.argv = ["x"]
    import importlib.util
    spec = importlib.util.spec_from_file_location("acc", os.path.join(HERE, "../e46/accept_small.py")); mod = importlib.util.module_from_spec(spec)
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(mod)
    L = mod.L
    img, given, own, part, gt = A.load(c, ds)
    if part not in ("sealed", "labelled"): return
    assert J.base_models.file(ds), "weights missing: set MASKCHECK_MODELS"
    if not hasattr(J, "_true_reference_probs"): J._true_reference_probs = J._reference_probs
    orig = J._true_reference_probs; memo = {}   # a fresh memo per volume
    J._reference_probs = lambda image, obj: memo[obj] if obj in memo else memo.setdefault(obj, orig(image, obj))   # one image per case: compute once
    rows = []
    for kind, ids in mod.draw_ids(c, ds):
        if kind == "own": continue
        t = [dice(given[i], gt) for i in ids] if kind == "labelled" else [float(L.loo[i]) for i in ids]
        ms = [given[i].astype(np.uint8) for i in ids]
        a = J.judge_v6(img, ms, ds); b = judge_v6_fixes(img, ms, ds)
        rows.append(dict(kind=kind, k=len(ids), truth=t, v6=[m["rank_score"] for m in a["masks"]], fixes=[m["rank_score"] for m in b["masks"]],
                         v6_acc=a["verdict"]["balanced"] == "accept", fixes_acc=b["verdict"]["balanced"] == "accept"))
    same = []
    if os.environ.get("COPIES") == "1":
        gk = sorted(given); base = judge_v6_fixes(img, [given[i].astype(np.uint8) for i in gk], ds); s0 = np.array([m["rank_score"] for m in base["masks"]])
        for i in range(len(gk)):
            out = judge_v6_fixes(img, [given[k].astype(np.uint8) for k in gk] + [(given[gk[i]] * 255).astype(np.uint8)], ds)   # the copy saved as 0/255
            s1 = np.array([m["rank_score"] for m in out["masks"]])
            same.append(bool(np.allclose(s1[:len(gk)], s0) and np.isclose(s1[-1], s0[i])))
    os.makedirs(OUT, exist_ok=True); json.dump(dict(case=c, ds=ds, part=part, rows=rows, copies_same=same), open(f, "w")); print(c, len(rows), all(same), flush=True)


def report():
    from scipy.stats import spearmanr
    R, C = [], []
    for f in glob.glob(f"{OUT}/*.json"):
        d = json.load(open(f)); C += d["copies_same"]
        for r in d["rows"]:
            t = np.array(r["truth"])
            for rule in ("v6", "fixes"):
                s = np.array(r[rule]) + 1e-9 * np.arange(len(t))[::-1]
                R.append(dict(ds=d["ds"], case=d["case"], kind=r["kind"], k=r["k"], rule=rule, rho=spearmanr(s, t)[0], best=t[np.argmax(s)] >= t.max() - 1e-12,
                              acc=r[f"{rule}_acc"], top=t[np.argmax(s)]))
    R = pd.DataFrame(R); rng = np.random.default_rng(0)
    out = ["# E53 tables: judge_v6_fixes against judge_v6, end to end with the shipped @loop weights", "",
           f"Copy check: {sum(C)} of {len(C)} cases give the same order with a 0/255 copy added.", "",
           "| object | truth | masks | v6 order | fixes order | difference (95% interval) | first is best: v6 / fixes | accepted: v6 / fixes |", "|---|---|---|---|---|---|---|---|"]
    for (ds, kind, k), g in R.groupby(["ds", "kind", "k"]):
        p = g.groupby(["case", "rule"])[["rho", "best", "acc"]].mean().unstack()
        d = (p.rho["fixes"] - p.rho["v6"]).values; bs = [rng.choice(d, len(d)).mean() for _ in range(2000)]
        out.append(f"| {ds} | {'real label' if kind == 'labelled' else 'leave-one-out Dice'} ({len(p)} volumes) | {k} | {p.rho['v6'].mean():.2f} | {p.rho['fixes'].mean():.2f} | "
                   f"{d.mean():+.2f} ({np.percentile(bs, 2.5):+.2f} to {np.percentile(bs, 97.5):+.2f}) | {p.best['v6'].mean():.0%} / {p.best['fixes'].mean():.0%} | {p.acc['v6'].mean():.0%} / {p.acc['fixes'].mean():.0%} |")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e53_tables.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        from sam_checks import cases
        ds = sys.argv[2]; k, n = map(int, sys.argv[3].split("/"))
        for c in cases(ds)[k::n]: run_case(c, ds)
    else: report()
