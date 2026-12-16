# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-learn"]
# ///
"""Freeze the overnight judge from the design tables (loop masks only): for each object and each situation (one mask, two
other masks, many), the by_job spot recipe chosen on ALL loop masks (checks, directions, centre and scale), a calibration
from the recipe score to the chance the mask is fine (isotonic, so 'quality' means the same on every image), and the
cut-offs for the three modes from conformal risk control counted per sequence or volume:
  cautious: at most 5% bad among accepted, balanced: 10%, lenient: 20%; reject below the score where 80% of masks are bad.
'Bad' = the worst quarter of that object's loop masks. Writes judge/params.json."""
import json, os, sys
import numpy as np, pandas as pd
from sklearn.isotonic import IsotonicRegression

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import designs as DS  # noqa

D = os.path.join(HERE, "..", "design")
C = pd.read_csv(f"{D}/cases.csv.gz"); M = pd.read_csv(f"{D}/masks.csv.gz").merge(C[["case", "dataset", "group", "part"]], on="case")
M = M[M.part == "loop"]; S = pd.read_csv(f"{D}/scores.csv.gz"); K = pd.read_csv(f"{D}/techniques.csv")
TWO = set(K.technique[K.needs_ranges == 1]); S["setting"] = DS.setting_of(S, None)
ALPHA = {"cautious": 0.05, "balanced": 0.10, "lenient": 0.20}
out = {"version": "overnight-4-" + os.environ.get("RECIPE", "simple"), "bad": "worst quarter of the object's loop masks", "objects": {}}
for ds in sorted(M.dataset.unique()):
    Md = M[M.dataset == ds].set_index("mask_id"); cut = Md.true_quality.quantile(.25); out["objects"][ds] = {"bad_below_true_quality": cut}
    for setting in ("zero", "two", "many"):
        sub = S[S.mask_id.isin(Md.index) & (S.setting == setting) & (S.status == "ok")]
        if sub.empty: continue
        W = sub.pivot_table(index="mask_id", columns="technique", values="value"); W = W.loc[:, W.notna().mean() > .5]
        cols = list(W.columns); X = W.values; m = Md.loc[W.index]; q = m.true_quality.values; case = m.case.values; grp = m.group.values
        P = DS.Prep(X, q, cols, TWO); Z = P(X)
        # 'simple' (default since the final look, 16 Dec 03:05): one mask -> average of every check; with other masks -> the single best
        # check on the loop. The by_job recipe (forward selection) lost its lead on the sealed and labelled volumes, so the plan's rule
        # "go back to the simpler version" applies. RECIPE=by_job rebuilds the earlier judge.
        if os.environ.get("RECIPE", "simple") == "by_job":
            use = DS.forward(Z, q, m.case.values, "spot")
        elif setting == "zero":
            use = list(range(len(cols)))
        else:
            use = [int(np.argmax([DS.job_objective(Z[:, j], q, case, "spot") for j in range(len(cols))]))]
        s = DS.nanmean(Z[:, use])
        iso = IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(s, (q >= cut).astype(float))
        qual = iso.predict(s); bad = q < cut
        cuts = {}
        n = len(set(grp))
        for mode, a in ALPHA.items():
            t_acc = 1.01
            for t in np.unique(np.round(qual, 4)):
                loss = pd.Series(bad & (qual >= t)).groupby(grp).sum() / pd.Series(qual >= t).groupby(grp).sum().replace(0, np.nan)
                if (n / (n + 1)) * loss.fillna(0).mean() + 1 / (n + 1) <= a: t_acc = float(t); break
            cuts[mode] = t_acc
        rej = float(np.max([t for t in np.unique(np.round(qual, 4)) if bad[qual <= t].mean() >= 0.8] or [0.0]))
        if setting == "zero" and ds in ("vesicle", "placenta"):  # cross-fitted check (verdict.py): the 10% promise fails for one vesicle mask,
            cuts = {k: 1.01 for k in cuts}                          # placenta has 11 volumes; so one 3D mask is never accepted (review only)
        rej = min(rej, cuts["lenient"] - 1e-4)  # the modes must agree: nothing a lenient reader accepts may be rejected
        acc_share = {mode: float((qual >= c).mean()) for mode, c in cuts.items()}
        out["objects"][ds][setting] = dict(checks=[cols[j] for j in use], sign=[float(P.sign[j]) for j in use], centre=[float(P.med[j]) for j in use],
                                           scale=[float(P.iqr[j]) for j in use], two_sided=[cols[j] in TWO for j in use],
                                           iso_x=[float(x) for x in iso.X_thresholds_], iso_y=[float(y) for y in iso.y_thresholds_],
                                           accept_from=cuts, reject_below=rej, share_accepted_on_loop=acc_share, n_masks=int(len(q)), n_groups=int(n))
        print(ds, setting, [cols[j] for j in use], {k: round(v, 3) for k, v in cuts.items()}, "reject <=", rej, {k: round(v, 2) for k, v in acc_share.items()})
json.dump(out, open(os.path.join(HERE, "params.json"), "w"), indent=1)
