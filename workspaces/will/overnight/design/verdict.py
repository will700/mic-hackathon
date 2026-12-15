# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "tabulate"]
# ///
"""Question 7: when do we accept, review or reject? Wrong accepts against the share sent to review, and a promise on
Accept by conformal risk control counted per milling sequence or volume.
    uv run verdict.py [designs...]
Bad = true quality below the dataset's worst-quarter cut (fixed per dataset). Scores are the out-of-fold spot scores.
Cut-off: chosen on the other folds' groups, applied to the left-out fold (cross-fitted), so the realised rate is honest.
Promise (Angelopoulos et al. 2022, conformal risk control): per group loss = share of its accepted masks that are bad;
pick the lowest cut t with (n/(n+1)) * mean_loss(t) + 1/(n+1) <= alpha. That bounds the EXPECTED bad share among accepted
in a new group. We also give a 90% upper bound from redrawing groups, which is the stricter reading.
"""
import sys
import numpy as np, pandas as pd
import compare as K

C, M, Dd = K.load("loop")
designs = sys.argv[1:] or ["one_check", "flat", "pillars", "by_job", "learned", "source_only"]
rows, curve = [], []
for (ds, setting), d0 in Dd[Dd.job == "spot"].groupby(["dataset", "setting"]):
    cut = M[M.dataset == ds].true_quality.quantile(0.25)
    for des in designs:
        d = d0[d0.design == des].copy()
        if d.empty: continue
        d["bad"] = d.true_quality < cut
        # curve: review the lowest-scored share r
        for r in (0.0, 0.1, 0.2, 0.3, 0.5):
            acc = d.score >= d.score.quantile(r)
            curve.append(dict(dataset=ds, setting=setting, design=des, reviewed=r, wrong_accept=d.bad[acc].mean(), bad_caught=1 - d.bad[acc].sum() / max(d.bad.sum(), 1)))
        # cross-fitted conformal risk control at alpha = 0.10
        for alpha in (0.05, 0.10, 0.20):
            real_bad, real_rev = [], []
            for f in sorted(d.fold.unique()):
                tr, te = d[d.fold != f], d[d.fold == f]
                groups = tr.group.unique(); n = len(groups)
                ts = np.unique(np.quantile(tr.score, np.linspace(0, 0.99, 100)))
                chosen = ts[-1]
                for t in ts:  # lowest cut that keeps the bound
                    loss = tr.groupby("group").apply(lambda g: g.bad[g.score >= t].mean() if (g.score >= t).any() else 0.0, include_groups=False)
                    if (n / (n + 1)) * loss.mean() + 1 / (n + 1) <= alpha:
                        chosen = t; break
                acc = te.score >= chosen
                real_bad.append(te[acc].groupby("group").bad.mean()); real_rev.append(1 - acc.mean())
            rb = pd.concat(real_bad)
            ub = np.percentile([rb.sample(len(rb), replace=True, random_state=s).mean() for s in range(1000)], 90)
            rows.append(dict(dataset=ds, setting=setting, design=des, alpha=alpha, bad_among_accepted=rb.mean(), upper90=ub,
                             share_reviewed=np.mean(real_rev), n_groups=d.group.nunique()))
pd.set_option("display.width", 200)
print("### Wrong accepts against share reviewed (out-of-fold scores; bad = worst quarter)\n")
print(pd.DataFrame(curve).pivot_table(index=["dataset", "setting", "design"], columns="reviewed", values="wrong_accept").round(3).to_markdown())
print("\n### Promise on Accept (conformal risk control, cut chosen on the other folds, counted per group)\n")
print(pd.DataFrame(rows).round(3).to_markdown(index=False))
