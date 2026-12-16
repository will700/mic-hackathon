# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""Lamella with two given model masks: which one-mask check picks the better one? (agreement gives both the same number)

usage: uv run lamella_two.py     -> e5/report_lamella_two.md
Every pair of the 3 given model masks of the 132 dev images (396 pairs). Quality = pixel agreement with the corrected mask. Measures: share of pairs
where the check picks the better mask (ties in truth dropped), and quality lost against the better one; each milling sequence once, 95% intervals.
"""
import itertools, json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402

CHECKS = ["shape_frag", "e3_ens_dice", "fit_edge", "sam2_amg_bf", "e2_s2_probe", "fit_self", "shape_layer"]
sp = json.load(open(f"{E.REPO}/shared/splits/lamella_split.json")); CL = {i: c["cluster_id"] for c in sp["clusters"] for i in c["ids"]}
Q = E.truth_table(); X = E.load_checks()
D = Q[(Q.dataset == "lamella") & Q.source.str.startswith("model_")].merge(X[CHECKS], left_on="mask_id", right_index=True)
rows = []
for c, g in D.groupby("case"):
    for a, b in itertools.combinations(range(len(g)), 2):
        A, B = g.iloc[a], g.iloc[b]
        if A.quality == B.quality: continue
        r = dict(case=c, seq=CL[c], lost_random=abs(A.quality - B.quality) / 2)
        for k in CHECKS:
            pickA = A[k] >= B[k]; better = A.quality > B.quality
            r[f"hit_{k}"] = float(pickA == better); r[f"lost_{k}"] = 0.0 if pickA == better else abs(A.quality - B.quality)
        rows.append(r)
R = pd.DataFrame(rows); S = R.drop(columns=["case"]).groupby("seq").mean(); rng = np.random.default_rng(0)
ci = lambda v: np.quantile([v[rng.integers(0, len(v), len(v))].mean() for _ in range(1000)], [.025, .975])
out = [f"# Lamella, two given model masks: which check picks the better one? ({len(R)} pairs, {len(S)} sequences; luck 50%)", "",
       "| check | picks the better (per sequence, 95%) | quality lost (pixel share) |", "|---|---|---|"]
for k in sorted(CHECKS, key=lambda k: -S[f"hit_{k}"].mean()):
    v = S[f"hit_{k}"].to_numpy(); lo, hi = ci(v); out.append(f"| {k} | {v.mean():.0%} ({lo:.0%} to {hi:.0%}) | {S[f'lost_{k}'].mean():.4f} |")
out.append(f"| random | 50% | {S.lost_random.mean():.4f} |")
txt = "\n".join(out); open(os.path.join(HERE, "report_lamella_two.md"), "w").write(txt); print(txt)
