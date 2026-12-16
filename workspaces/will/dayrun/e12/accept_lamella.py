# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E12b: Accept ONE given lamella model mask? Scores: loose pieces (shape_frag), our fold-model reference (e3_ens_dice), their rank average (fixed before looking).
Bad = worst quarter of the 396 given model masks (pixel agreement with the corrected mask). Cut chosen on 4 dev folds (by sequence) as the lowest whose accepted
masks are at most 5 / 10 / 20% bad, applied to the 5th fold (the split's own dev folds). usage: uv run accept_lamella.py -> e12/report_e12_lamella.md"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402
sp = json.load(open(f"{E.REPO}/shared/splits/lamella_split.json")); FOLD = {i: int(f.split("_")[1]) for f, ids in sp["dev_folds"].items() for i in ids}
Q = E.truth_table(); X = E.load_checks()
D = Q[(Q.dataset == "lamella") & Q.source.str.startswith("model_")].merge(X[["shape_frag", "e3_ens_dice"]], left_on="mask_id", right_index=True)
D["avg"] = D[["shape_frag", "e3_ens_dice"]].rank(pct=True).mean(axis=1); D["fold"] = D.case.map(FOLD); cut = D.quality.quantile(.25); D["bad"] = D.quality < cut
out = [f"# E12b: Accept one given lamella model mask? (396 masks; bad = pixel agreement below {cut:.4f}; cross-fitted over the 5 dev folds)", "",
       "| score | mode | accepted | bad among accepted | bad masks accepted |", "|---|---|---|---|---|"]
for sc in ("shape_frag", "e3_ens_dice", "avg"):
    for mode, a in (("cautious", .05), ("balanced", .10), ("lenient", .20)):
        took = np.zeros(len(D), bool)
        for k in range(5):
            tr = D[D.fold != k]; t = np.inf
            for c in np.sort(tr[sc].unique()):
                sel = tr[sc] >= c
                if sel.sum() >= 10 and tr.bad[sel].mean() <= a: t = c; break
            took[(D.fold == k).to_numpy()] = D[sc].to_numpy()[(D.fold == k).to_numpy()] >= t
        b = D.bad.to_numpy()
        out.append(f"| {sc} | {mode} ({a:.0%}) | {took.mean():.0%} | {b[took].mean() if took.any() else float('nan'):.0%} | {b[took].sum() / b.sum():.0%} |")
txt = "\n".join(out); open(os.path.join(HERE, "report_e12_lamella.md"), "w").write(txt); print(txt)
