# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E5 lamella: one given model mask at a time, can a plain rank average of a few checks beat loose pieces (shape_frag, 0.84)?

usage: uv run lamella_combo.py
Candidates fixed before looking: every subset (size 1 to 3) of shape_frag, e3_ens_dice, sam2_amg_bf, fit_edge, e2_s2_probe. The subset is chosen on 4
dev folds by AUROC (worst quarter of the 396 given model masks), scored on the 5th; the 5 held-out folds are pooled. Same for 'corrected first' (top-1 among 4 given,
choosing by top-1). Ranks are taken within the whole set of masks scored (no per-image information).
"""
import itertools, json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402

CHECKS = ["shape_frag", "e3_ens_dice", "sam2_amg_bf", "fit_edge", "e2_s2_probe"]
SUBSETS = [s for k in (1, 2, 3) for s in itertools.combinations(CHECKS, k)]
sp = json.load(open(f"{E.REPO}/shared/splits/lamella_split.json"))
FOLD = {i: int(f.split("_")[1]) for f, ids in sp["dev_folds"].items() for i in ids}; CL = {i: c["cluster_id"] for c in sp["clusters"] for i in c["ids"]}
Q = E.truth_table(); X = E.load_checks()
D = Q[Q.dataset == "lamella"].merge(X[CHECKS], left_on="mask_id", right_index=True)
D["fold"] = D.case.map(FOLD); D["group"] = D.case.map(CL)


def score(d, s):
    return d[list(s)].rank(pct=True).mean(axis=1).to_numpy()


def top1(d, v):
    d = d.assign(v=v); h = []
    for c, g in d.groupby("case"):
        t = g.v.to_numpy() == g.v.max(); h.append(t[g.source.to_numpy() == "proofread"].sum() / t.sum())
    return np.mean(h)


out = ["# E5 lamella: rank averages chosen inside folds (one given mask)", ""]
for job in ["spot", "top1"]:
    d0 = D[D.source.str.startswith("model_")] if job == "spot" else D[D.source != "track1"]
    cut = d0.quality.quantile(.25); held = []; chosen = []
    for f in range(5):
        tr, te = d0[d0.fold != f], d0[d0.fold == f]
        val = {s: (E.auroc(score(tr, s), (tr.quality < cut).to_numpy()) if job == "spot" else top1(tr, score(tr, s))) for s in SUBSETS}
        best = max(val, key=val.get); chosen.append("+".join(best))
        held.append(te.assign(v=score(te, best)))
    H = pd.concat(held)
    if job == "spot":
        B = E.boot_groups(H.group.to_numpy()); bad = (H.quality < cut).to_numpy()
        res = {"chosen in folds": H.v.to_numpy(), "shape_frag alone": H.shape_frag.to_numpy()}
        for n, v in res.items():
            bs = [E.auroc(v[b], bad[b]) for b in B]; out.append(f"- spot, {n}: {E.auroc(v, bad):.2f} ({np.nanquantile(bs, .025):.2f} to {np.nanquantile(bs, .975):.2f})")
        dd = [E.auroc(res['chosen in folds'][b], bad[b]) - E.auroc(res['shape_frag alone'][b], bad[b]) for b in B]
        out.append(f"- spot, chosen minus shape_frag: {np.mean(dd):+.2f} ({np.nanquantile(dd, .025):+.2f} to {np.nanquantile(dd, .975):+.2f})")
    else:
        out.append(f"- corrected first, chosen in folds: {top1(H, H.v.to_numpy()):.0%} per image")
    out.append(f"- chosen per fold: {', '.join(chosen)}"); out.append("")
txt = "\n".join(out); open(os.path.join(HERE, "report_lamella_combo.md"), "w").write(txt); print(txt)
