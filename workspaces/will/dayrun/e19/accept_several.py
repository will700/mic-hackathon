# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E19 (Yoel's question after the 16 Dec call): 3D with three or more masks always goes to Review. Can the judge Accept there?
Judge v5 orders by agreement; the verdict is about the top mask. For 3 random given masks (30 draws per volume) and for all given masks: top = highest median Dice with
the others. Accept if the top mask's score >= t, score = (a) its agreement, (b) its Dice with the reference (half-trained u2d_s0, e3sub_ens1_dice), (c) the lower of the two
ranks... kept simple: (a) and (b). t chosen on 4 volume folds (lowest cut whose accepted tops are at most 5 / 10 / 20% bad), applied to the 5th; 20 fold splits.
Bad = top mask's Dice with the vote below the 25% quantile of all given masks (the E12 line). CAVEAT: truth = vote of all given masks, which favours (a).
usage: uv run accept_several.py -> e19/report_e19.md"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402

Q = E.truth_table().set_index("mask_id"); X = E.load_checks()
out = ["# E19: Accept with three or more given 3D masks? (verdict on the top mask by agreement; cross-fitted by volume; truth = vote, which favours agreement)", ""]
for ds in ["vesicle", "placenta"]:
    P = [json.load(open(f)) for f in sorted(glob.glob(f"{E.DW}/pairs/*.json"))]
    P = [p for p in P if Q.loc[p["masks"][0], "dataset"] == ds and Q.loc[p["masks"][0], "part"] in ("loop", "sealed")]
    cut = Q[(Q.dataset == ds) & (Q.source == "given") & Q.part.isin(["loop", "sealed"])].quality.quantile(.25)
    for n in (3, "all"):
        rows = []
        for vi, p in enumerate(P):
            D = np.array(p["dice"]); ks = p["masks"]; rng = np.random.default_rng(vi)
            for s in range(1 if n == "all" else 30):
                sub = np.arange(len(ks)) if n == "all" else rng.choice(len(ks), n, replace=False)
                ag = [np.median([D[a, b] for b in sub if b != a]) for a in sub]; top = sub[int(np.argmax(ag))]
                rows.append(dict(v=p["case"], agree=max(ag), ref=X.loc[ks[top], "e3sub_ens1_dice"], q=Q.loc[ks[top], "quality"]))
        R = pd.DataFrame(rows); R["bad"] = R.q < cut; vols = R.v.unique()
        out += [f"## {ds}, {n} masks ({len(vols)} volumes; {R.bad.mean():.0%} of top masks bad)", "", "| score | mode | accepted | bad among accepted |", "|---|---|---|---|"]
        for sc in ("agree", "ref"):
            for mode, a in (("cautious", .05), ("balanced", .10), ("lenient", .20)):
                acc, bad = [], []
                for rep in range(20):
                    f = R.v.map(dict(zip(vols, np.random.default_rng(rep).permutation(len(vols)) % 5))).to_numpy(); took = np.zeros(len(R), bool)
                    for k in range(5):
                        tr = R[f != k]; t = next((c for c in np.sort(tr[sc].unique()) if (tr[sc] >= c).sum() >= 5 and tr.bad[tr[sc] >= c].mean() <= a), np.inf)
                        took[f == k] = R[sc].to_numpy()[f == k] >= t
                    acc.append(took.mean()); bad.append(R.bad.to_numpy()[took].mean() if took.any() else np.nan)
                out.append(f"| {sc} | {mode} ({a:.0%}) | {np.mean(acc):.0%} | {np.nanmean(bad):.0%} |")
        out.append("")
txt = "\n".join(out); open(os.path.join(HERE, "report_e19.md"), "w").write(txt); print(txt)

# cut-offs on the top mask's agreement (median Dice with the others), fitted on all loop + sealed volumes, all given masks (what a judge would use)
lines = ["## Cut-offs on the top mask's agreement, all given masks, fitted on all loop + sealed volumes", ""]
for ds in ["vesicle", "placenta"]:
    P = [json.load(open(f)) for f in sorted(glob.glob(f"{E.DW}/pairs/*.json"))]
    P = [p for p in P if Q.loc[p["masks"][0], "dataset"] == ds and Q.loc[p["masks"][0], "part"] in ("loop", "sealed")]
    cut = Q[(Q.dataset == ds) & (Q.source == "given") & Q.part.isin(["loop", "sealed"])].quality.quantile(.25); rows = []
    for p in P:
        D = np.array(p["dice"]); ag = [np.median([D[a, b] for b in range(len(D)) if b != a]) for a in range(len(D))]; t = int(np.argmax(ag))
        rows.append(dict(agree=max(ag), bad=Q.loc[p["masks"][t], "quality"] < cut))
    R = pd.DataFrame(rows)
    c = {m: next((round(float(x), 3) for x in np.sort(R.agree.unique()) if (R.agree >= x).sum() >= 5 and R.bad[R.agree >= x].mean() <= a), None) for m, a in (("cautious", .05), ("balanced", .10), ("lenient", .20))}
    lines.append(f"- {ds}: top masks' agreement ranges {R.agree.min():.3f} to {R.agree.max():.3f}; accept from {c} ({int(R.bad.sum())} of {len(R)} tops bad)")
txt2 = "\n".join(lines); open(os.path.join(HERE, "report_e19.md"), "a").write("\n" + txt2 + "\n"); print(txt2)
