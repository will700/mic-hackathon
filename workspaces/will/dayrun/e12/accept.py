# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E12: can the judge Accept one given 3D mask on the reference's word? (question 7 with one mask)

usage: uv run accept.py       -> e12/report_e12.md
Score = Dice with one reference model (e3sub_ens1_dice, the model the app would run). Bad = true Dice (against the vote) below the dataset's 25% quantile of
given masks, a fixed number per dataset. Accept if score >= t. t is chosen on 4 folds of volumes as the lowest cut whose accepted masks are at most
{5, 10, 20}% bad (cautious, balanced, lenient), then applied to the 5th fold; folds pooled; repeated over 20 random fold splits. Loop and sealed volumes.
"""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402

Q = E.truth_table(); X = E.load_checks(); out = ["# E12: Accept one given 3D mask on the reference's word? (cross-fitted by volume, truth = vote)", ""]
for ds in ["vesicle", "placenta"]:
    D = Q[(Q.dataset == ds) & (Q.source == "given") & Q.part.isin(["loop", "sealed"])].merge(X[["e3sub_ens1_dice"]], left_on="mask_id", right_index=True)
    cut = D.quality.quantile(.25); D["bad"] = D.quality < cut; vols = D.case.unique()
    out += [f"## {ds}: {len(vols)} volumes, {len(D)} masks, bad = true Dice below {cut:.3f} ({D.bad.mean():.0%} of masks)", "",
            "| mode (target bad among accepted) | accepted | bad among accepted (95% over splits) | bad masks accepted |", "|---|---|---|---|"]
    for mode, a in (("cautious", .05), ("balanced", .10), ("lenient", .20)):
        acc, badacc, caught = [], [], []
        for rep in range(20):
            rng = np.random.default_rng(rep); fold = dict(zip(vols, rng.permutation(len(vols)) % 5)); f = D.case.map(fold).to_numpy(); took = np.zeros(len(D), bool)
            for k in range(5):
                tr = D[f != k]; s = np.sort(tr.e3sub_ens1_dice.unique()); t = np.inf
                for c in s:
                    sel = tr.e3sub_ens1_dice >= c
                    if sel.sum() >= 5 and tr.bad[sel].mean() <= a: t = c; break
                took[f == k] = D.e3sub_ens1_dice.to_numpy()[f == k] >= t
            acc.append(took.mean()); badacc.append(D.bad.to_numpy()[took].mean() if took.any() else np.nan); caught.append(D.bad.to_numpy()[took].sum() / D.bad.sum())
        q = lambda v: f"{np.nanmean(v):.0%} ({np.nanquantile(v, .025):.0%} to {np.nanquantile(v, .975):.0%})"
        out.append(f"| {mode} ({a:.0%}) | {np.mean(acc):.0%} | {q(badacc)} | {np.mean(caught):.0%} |")
    out.append("")
txt = "\n".join(out); open(os.path.join(HERE, "report_e12.md"), "w").write(txt); print(txt)

# cut-offs for the app, fitted on all loop and sealed volumes (what a judge would use; the numbers above are the honest, cross-fitted ones)
lines = ["## Cut-offs on the reference's Dice, fitted on all loop and sealed volumes (for the app)", ""]
for ds in ["vesicle", "placenta"]:
    D = Q[(Q.dataset == ds) & (Q.source == "given") & Q.part.isin(["loop", "sealed"])].merge(X[["e3sub_ens1_dice"]], left_on="mask_id", right_index=True)
    D["bad"] = D.quality < D.quality.quantile(.25); s = np.sort(D.e3sub_ens1_dice.unique()); cuts = {}
    for mode, a in (("cautious", .05), ("balanced", .10), ("lenient", .20)):
        cuts[mode] = next((round(float(c), 3) for c in s if (D.e3sub_ens1_dice >= c).sum() >= 5 and D.bad[D.e3sub_ens1_dice >= c].mean() <= a), None)
    lines.append(f"- {ds}: accept from {cuts}")
txt2 = "\n".join(lines); open(os.path.join(HERE, "report_e12.md"), "a").write("\n" + txt2 + "\n"); print(txt2)
