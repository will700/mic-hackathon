# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E32b (test queue does-a-lab-s-own-limit-work-for, Yoel): a lab with ONE of our 11 models sets its own one-mask Accept limit from k checked volumes,
where a person only says good or not good, and is wrong on 0, 10 or 20% of the masks. Score = Dice with the cross-half reference (e3sub_ens1_dice);
truth = vote Dice; bad = below the fair (leave-one-out) line. Cut = the lowest score whose accepted checked masks are at most 10% "not good" by the person's
answers (at least 1 accepted); applied to the model's masks on all other volumes. 200 draws per setting. Compared with the shipped limit (balanced Dice cut,
calibration_loop.json) and with accepting everything. Vesicles and placenta, loop + sealed volumes; one mask per volume per model.
usage (repo root): uv run workspaces/will/dayrun/e32/lab_calib_models.py -> e32/report_e32b.md"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402
CAL = json.load(open(os.path.join(HERE, "../reference/calibration_loop.json")))
Q = E.truth_table(); X = E.load_checks(); out = ["# E32b: a lab's own Accept limit, per model, from good / not good answers (target 10% bad; truth = vote, fair line)", ""]
for ds in ("vesicle", "placenta"):
    line = E.fair_line(ds); ship = CAL[ds]["dice_cuts"]["balanced"]
    A = Q[(Q.dataset == ds) & (Q.source == "track1") & Q.part.isin(["loop", "sealed"])].merge(X[["e3sub_ens1_dice"]], left_on="mask_id", right_index=True).dropna()
    A = A.assign(s=A.e3sub_ens1_dice, bad=A.quality < line, recipe=A.mask_id.str.split("/").str[1])
    out += [f"## {ds}: {A.case.nunique()} volumes; bad = vote Dice below {line:.3f}", "",
            "| model | bad overall | accept all | shipped limit: accepted / bad | k | answers wrong | lab limit: accepted (median) / bad (median, 90th) | draws over 10% bad |", "|---|---|---|---|---|---|---|---|"]
    summ = []
    for rec, D in A.groupby("recipe"):
        vols = np.array(sorted(D.case.unique())); sa = D.s >= ship
        base = f"| {rec} | {D.bad.mean():.0%} | 100% / {D.bad.mean():.0%} | {sa.mean():.0%} / {D.bad[sa].mean() if sa.any() else float('nan'):.0%} |"
        for k in (3, 5, 10):
            for noise in (0, .1, .2):
                rng = np.random.default_rng(k * 100 + int(noise * 100)); accs, bads = [], []
                for _ in range(200):
                    cal = set(rng.choice(vols, k, replace=False)); tr, te = D[D.case.isin(cal)], D[~D.case.isin(cal)]
                    said_bad = tr.bad.values ^ (rng.random(len(tr)) < noise); cut = np.inf
                    for v in np.sort(tr.s.unique()):
                        a = tr.s.values >= v
                        if said_bad[a].mean() <= .10: cut = v; break
                    acc = te.s >= cut; accs.append(acc.mean()); bads.append(te.bad[acc].mean() if acc.any() else np.nan)
                b = np.array(bads); summ.append(dict(rec=rec, k=k, noise=noise, over=np.nanmedian(b) > .10 if np.isfinite(b).any() else False, acc=np.median(accs), bad=np.nanmedian(b) if np.isfinite(b).any() else np.nan, over_share=np.mean(b[np.isfinite(b)] > .10) if np.isfinite(b).any() else 0))
                if k == 5 or (k in (3, 10) and noise == 0):
                    out.append(f"{base if (k == 3 and noise == 0) else '| | | | |'} {k} | {noise:.0%} | {np.median(accs):.0%} / {np.nanmedian(b) if np.isfinite(b).any() else float('nan'):.0%}, {np.nanquantile(b, .9) if np.isfinite(b).any() else float('nan'):.0%} | {np.mean(b[np.isfinite(b)] > .10) if np.isfinite(b).any() else 0:.0%} |")
    S = pd.DataFrame(summ)
    out += ["", "Models whose median lab ends above 10% bad, and the median over models of accepted / bad:", ""]
    for (k, noise), g in S.groupby(["k", "noise"]):
        out.append(f"- k = {k}, answers wrong {noise:.0%}: {int(g.over.sum())} of {len(g)} models with the median lab above 10%; models where over 20% of labs end above 10%: {int((g.over_share > .2).sum())}; accepted (median over models) {g.acc.median():.0%}, bad {g.bad.median():.0%}")
    out.append("")
txt = "\n".join(out); open(os.path.join(HERE, "report_e32b.md"), "w").write(txt); print(txt)
