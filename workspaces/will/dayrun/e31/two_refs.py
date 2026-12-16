# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E31: can a second reference from a different model family restore the vesicle Accept on real model masks (E22 broke it)?
References = two of our trained models' masks for the volume (never trained on it): A = u2d_s0 (the shipped reference's recipe), B = u3d_long (3D family).
Score = min(Dice with A, Dice with B), or Dice with A alone (as shipped). Candidates: the given masks (where cut-offs are set) and our other 9 model masks
(real mistakes; the two reference recipes are left out of the candidates). Truth = vote; bad = vote Dice below the E12 line. Vesicles and placenta, sealed volumes
(as E22: the shipped reference trained on loop), also loop volumes for the given-mask cut (A and B never trained on the volume they score).
Cut per mode = the lowest score whose accepted GIVEN masks are at most the target bad (5/10/20%), chosen on 4 volume folds, applied to the 5th; then the same cut on the model masks.
usage (repo root): uv run workspaces/will/dayrun/e31/two_refs.py -> e31/report_e31.md"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "../e1"))
import evaluate as E  # noqa: E402
from sam_checks import volume, cases  # noqa: E402
A, B = "u2d_s0", "u3d_long"; Q = E.truth_table().set_index("mask_id"); rows = []
d = lambda a, b: float(2 * (a & b).sum() / max(a.sum() + b.sum(), 1))
for ds in ("vesicle", "placenta"):
    for c in cases(ds):
        if Q.part.get(f"{c}/{A}") not in ("loop", "sealed"): continue
        img, M = volume(c, ds); ra, rb = M.get(f"{c}/{A}"), M.get(f"{c}/{B}")
        if ra is None or rb is None: continue
        ra, rb = ra[1] > 0, rb[1] > 0
        for k, (s, m) in M.items():
            if k.endswith("/" + A) or k.endswith("/" + B): continue
            m = m > 0; rows.append(dict(ds=ds, case=c, part=Q.part[k], src=s, a=d(m, ra), b=d(m, rb), q=Q.quality[k]))
        print(c, flush=True)
R = pd.DataFrame(rows); R["mn"] = R[["a", "b"]].min(axis=1); out = ["# E31: two references from different families for the Accept (truth = vote)", ""]
for ds, D in R.groupby("ds"):
    G = D[D.src == "given"]; line = G.quality if False else G.q.quantile(.25); D = D.assign(bad=D.q < line)
    vols = np.array(sorted(D.case.unique())); fold = dict(zip(vols, np.random.default_rng(0).permutation(len(vols)) % 5)); D["fold"] = D.case.map(fold)
    out += [f"## {ds}: {D.case.nunique()} volumes; bad = vote Dice below {line:.3f}", "", "| score | mode | given: accepted / bad | model masks: accepted / bad |", "|---|---|---|---|"]
    for sc in ("a", "mn"):
        for mode, t in (("cautious", .05), ("balanced", .10), ("lenient", .20)):
            acc = np.zeros(len(D), bool)
            for f in range(5):
                tr = D[(D.fold != f) & (D.src == "given")]; cut = np.inf
                for v in np.sort(tr[sc].unique()):
                    a = tr[tr[sc] >= v]
                    if len(a) >= 5 and a.bad.mean() <= t: cut = v; break
                te = (D.fold == f).values; acc[te] = D[sc].values[te] >= cut
            g, o = (D.src == "given").values, (D.src == "track1").values
            f_ = lambda m: f"{acc[m].mean():.0%} / {D.bad.values[m & acc].mean() if (m & acc).any() else float('nan'):.0%}"
            out.append(f"| {'Dice with A (shipped)' if sc == 'a' else 'min(Dice with A, Dice with B)'} | {mode} ({t:.0%}) | {f_(g)} | {f_(o)} |")
    out.append("")
txt = "\n".join(out); open(os.path.join(HERE, "report_e31.md"), "w").write(txt); print(txt)
