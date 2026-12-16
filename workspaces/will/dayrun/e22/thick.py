# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E22: the reference is too kind to vesicle masks that are too thick (E13: 11 of the 15 bad masks it trusts). Does penalising extra voxels
against the reference help? One given 3D mask at a time, truth = vote (loop + sealed volumes; labelled volumes not used).
Score = Dice with the reference (e3sub_ens1_dice) - w * max(0, s), s = (extra - missing) / (extra + missing) voxels against the reference (E10 counts).
w in {0, .01, .02, .05, .1, .2} chosen inside 5 volume folds by order (Spearman inside a volume); held-out order and spot compared with w = 0.
usage (repo root): uv run workspaces/will/dayrun/e22/thick.py
"""
import glob, json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402
W = [0, .01, .02, .05, .1, .2]
Q = E.truth_table(); X = E.load_checks()
s = {}
for f in glob.glob(f"{E.DW}/e10/*.json"):
    for k, v in json.load(open(f))["masks"].items():
        r = v["ref"]; ex, mi = r[1] + r[2], r[0] + r[3]; s[k] = (ex - mi) / max(ex + mi, 1)
out = ["# E22: penalise extra voxels against the reference (one given 3D mask, truth = vote)", ""]
for ds in ["vesicle", "placenta"]:
    D = Q[(Q.dataset == ds) & (Q.source == "given") & Q.part.isin(["loop", "sealed"])].merge(X[["e3sub_ens1_dice"]], left_on="mask_id", right_index=True)
    D["s"] = D.mask_id.map(s); D = D.dropna(subset=["s"])
    cases = np.array(sorted(D.case.unique())); fold = {c: i % 5 for i, c in enumerate(np.random.default_rng(0).permutation(cases))}
    D["fold"] = D.case.map(fold); cut = D.groupby("case").quality.transform(lambda q: q.quantile(.25))
    D["bad"] = D.quality < cut

    def sc(d, w): return d.e3sub_ens1_dice - w * d.s.clip(lower=0)

    def order(d, v): return np.nanmean([E.spearman_case(v[d.case == c], d.quality[d.case == c]) for c in d.case.unique()])
    held = []; chosen = []
    for f in range(5):
        tr, te = D[D.fold != f], D[D.fold == f]
        val = {w: order(tr, sc(tr, w)) for w in W}; b = max(val, key=val.get); chosen.append(b); held.append(te.assign(v=sc(te, b), v0=sc(te, 0)))
    H = pd.concat(held)
    per = H.groupby("case").apply(lambda d: E.spearman_case(d.v, d.quality) - E.spearman_case(d.v0, d.quality), include_groups=False)
    rng = np.random.default_rng(0); bs = [per.iloc[rng.integers(0, len(per), len(per))].mean() for _ in range(2000)]
    out += [f"## {ds} ({D.case.nunique()} volumes, {len(D)} masks)", "",
            f"- share of masks thicker than the reference (s > 0): {(D.s > 0).mean():.0%}; among bad masks {(D[D.bad].s > 0).mean():.0%}",
            "- all volumes, by w: " + ", ".join(f"{w}: order {order(D, sc(D, w)):.3f}, spot {E.auroc(sc(D, w), D.bad):.3f}" for w in W),
            f"- chosen in folds: {chosen}; held-out order {order(H, H.v):.3f} vs w=0 {order(H, H.v0):.3f}; difference per volume {per.mean():+.3f} ({np.quantile(bs, .025):+.3f} to {np.quantile(bs, .975):+.3f})",
            f"- held-out spot {E.auroc(H.v, H.bad):.3f} vs {E.auroc(H.v0, H.bad):.3f}", ""]
txt = "\n".join(out); open(os.path.join(HERE, "report_e22.md"), "w").write(txt); print(txt)
