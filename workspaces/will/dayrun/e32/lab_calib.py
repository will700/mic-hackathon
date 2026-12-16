# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E32 (test queue how-many-checked-volumes-does-a-lab-need): a lab sets its own one-mask Accept limit from k checked volumes of its own model masks.
Masks: our 11 models' masks per volume (a lab's model output, real mistakes); score = Dice with the cross-half reference (e3sub_ens1_dice: never trained on the
volume); truth = vote Dice; bad = below the E12 line (worst quarter of the GIVEN masks). For k in 1, 2, 3, 5, 10: 200 draws of k calibration volumes (loop + sealed),
cut = the lowest score whose accepted calibration masks are at most 10% bad (none if no cut does); applied to all other volumes. Also: one recipe only (a lab with
one model: u3d_s0), where the lab's masks are all one kind. Labelled volumes not used.
usage (repo root): uv run workspaces/will/dayrun/e32/lab_calib.py -> e32/report_e32.md"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402
CAL = float(os.environ.get("CAL", ".10")); Q = E.truth_table(); X = E.load_checks(); out = [f"# E32: a lab sets its own one-mask Accept limit from k checked volumes (cut set for {CAL:.0%} bad on them, promise 10%; truth = vote)", ""]
for ds in ("vesicle", "placenta"):
    line = Q[(Q.dataset == ds) & (Q.source == "given") & Q.part.isin(["loop", "sealed"])].quality.quantile(.25)
    A = Q[(Q.dataset == ds) & (Q.source == "track1") & Q.part.isin(["loop", "sealed"])].merge(X[["e3sub_ens1_dice"]], left_on="mask_id", right_index=True).dropna()
    A = A.assign(s=A.e3sub_ens1_dice, bad=A.quality < line, recipe=A.mask_id.str.split("/").str[1])
    out += [f"## {ds}: {A.case.nunique()} volumes, {len(A)} model masks, {A.bad.mean():.0%} bad (vote Dice below {line:.3f})", "",
            "| lab's masks | k checked volumes | draws with a cut | accepted (median, 10th to 90th) | bad among accepted (median, 90th; share of draws over 10% / 20%) |", "|---|---|---|---|---|"]
    for who, D in (("all 11 models", A), ("one model (u3d_s0)", A[A.recipe == "u3d_s0"])):
        vols = np.array(sorted(D.case.unique())); rng = np.random.default_rng(0)
        for k in (1, 2, 3, 5, 10):
            accs, bads = [], []
            for _ in range(200):
                cal = set(rng.choice(vols, k, replace=False)); tr, te = D[D.case.isin(cal)], D[~D.case.isin(cal)]; cut = np.inf
                for v in np.sort(tr.s.unique()):
                    a = tr[tr.s >= v]
                    if a.bad.mean() <= CAL: cut = v; break
                acc = te.s >= cut; accs.append(acc.mean()); bads.append(te.bad[acc].mean() if acc.any() else np.nan)
            b = np.array(bads); ok = ~np.isnan(b)
            out.append(f"| {who} | {k} | {ok.mean():.0%} | {np.median(accs):.0%} ({np.quantile(accs, .1):.0%} to {np.quantile(accs, .9):.0%}) | "
                       f"{np.nanmedian(b):.0%}, {np.nanquantile(b, .9):.0%}; {np.mean(b[ok] > .10):.0%} / {np.mean(b[ok] > .20):.0%} |")
    out.append("")
txt = "\n".join(out); open(os.path.join(HERE, "report_e32.md" if CAL == .10 else f"report_e32_cal{int(CAL * 100)}.md"), "w").write(txt); print(txt)
