# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E5 3D: one given mask at a time, does a rank average of the reference (one 2D model, e3sub_ens1_dice) with ONE other check beat the reference alone?

usage: uv run combo3d.py
Candidates fixed before looking: the reference alone, or the reference plus one of fit_self, fit_fisher, fit_edge, shape_zjump, sam2_amg_bf, e2_s2_probe, e2_s2_fisher.
Chosen on 4 folds of volumes (fixed by volume name), scored on the 5th, pooled; job = order inside a volume (Spearman) and spot (worst quarter). Truth = vote.
"""
import os, sys, zlib
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402

REF = "e3sub_ens1_dice"; OTHER = ["fit_self", "fit_fisher", "fit_edge", "shape_zjump", "sam2_amg_bf", "e2_s2_probe", "e2_s2_fisher"]
CANDS = [(REF,)] + [(REF, o) for o in OTHER]
Q = E.truth_table(); X = E.load_checks(); out = ["# E5 3D: reference alone or with one more check (one given mask; chosen inside volume folds; truth = vote)", ""]
for ds in ["vesicle", "placenta"]:
    D = Q[(Q.dataset == ds) & (Q.source == "given") & Q.part.isin(["loop", "sealed"])].merge(X[[REF] + OTHER], left_on="mask_id", right_index=True)
    D["group"] = D.case; D["fold"] = [zlib.crc32(c.encode()) % 5 for c in D.case]; cut = D.quality.quantile(.25)
    sc = lambda d, s: d[list(s)].rank(pct=True).mean(axis=1).to_numpy()
    order = lambda d, v: np.nanmean([pd.Series(v[(d.case == c).to_numpy()]).rank().corr(pd.Series(d.quality.to_numpy()[(d.case == c).to_numpy()]).rank()) for c in d.case.unique()])
    for job in ["order", "spot"]:
        held, chosen = [], []
        for f in range(5):
            tr, te = D[D.fold != f], D[D.fold == f]
            val = {s: (order(tr, sc(tr, s)) if job == "order" else E.auroc(sc(tr, s), (tr.quality < cut).to_numpy())) for s in CANDS}
            best = max(val, key=val.get); chosen.append("+".join(best)); held.append(te.assign(v=sc(te, best), r=te[REF].rank(pct=True)))
        H = pd.concat(held)
        if job == "order":
            per = H.groupby("case").apply(lambda d: (d.v.rank().corr(d.quality.rank()), d.r.rank().corr(d.quality.rank())), include_groups=False)
            a = np.array([p[0] for p in per]); b = np.array([p[1] for p in per]); rng = np.random.default_rng(0)
            bs = [(a - b)[rng.integers(0, len(a), len(a))].mean() for _ in range(1000)]
            out.append(f"- {ds}, order: chosen {np.nanmean(a):.2f}, reference alone {np.nanmean(b):.2f}, difference {np.nanmean(a - b):+.3f} ({np.nanquantile(bs, .025):+.3f} to {np.nanquantile(bs, .975):+.3f}); chosen: {', '.join(chosen)}")
        else:
            B = E.boot_groups(H.group.to_numpy()); bad = (H.quality < cut).to_numpy()
            dd = [E.auroc(H.v.to_numpy()[b], bad[b]) - E.auroc(H.r.to_numpy()[b], bad[b]) for b in B]
            out.append(f"- {ds}, spot: chosen {E.auroc(H.v.to_numpy(), bad):.2f}, reference alone {E.auroc(H.r.to_numpy(), bad):.2f}, difference {np.nanmean(dd):+.3f} ({np.nanquantile(dd, .025):+.3f} to {np.nanquantile(dd, .975):+.3f}); chosen: {', '.join(chosen)}")
txt = "\n".join(out); open(os.path.join(HERE, "report_combo3d.md"), "w").write(txt); print(txt)
