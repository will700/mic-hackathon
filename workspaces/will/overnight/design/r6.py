# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "tabulate"]
# ///
"""R6 / D9: should a bad image mean Review? Keep one design's out-of-fold spot score. Send to review by the score alone,
then by the score plus an image-problem index (noise, darkness, low contrast, stripes; ranks fitted on the other folds,
weight w chosen on the other folds from 0, 0.25, 0.5, 1). Compare wrong accepts at the same share reviewed.
Interval: paired, redrawing groups."""
import sys
import numpy as np, pandas as pd
import compare as K

C, M, Dd = K.load("loop")
C = C.set_index("case")
feats = ["img_noise", "img_dark_share", "img_contrast", "img_stripes"]
sign = {"img_noise": 1, "img_dark_share": 1, "img_contrast": -1, "img_stripes": 1}
design = sys.argv[1] if len(sys.argv) > 1 else "by_job"
rows = []
for (ds, setting), d in Dd[(Dd.job == "spot") & (Dd.design == design)].groupby(["dataset", "setting"]):
    cut = M[M.dataset == ds].true_quality.quantile(0.25)
    d = d.copy(); d["bad"] = d.true_quality < cut
    X = C.loc[d.case, feats].values * np.array([sign[f] for f in feats])
    out = []
    for f in sorted(d.fold.unique()):
        tr, te = (d.fold != f).values, (d.fold == f).values
        z = (X - np.nanmedian(X[tr], 0)) / (np.nanstd(X[tr], 0) + 1e-9)
        prob = np.nanmean(z, 1)
        sc = (d.score.values - np.median(d.score.values[tr])) / (d.score.values[tr].std() + 1e-9)
        def wa(s, sel, r):
            acc = s[sel] >= np.quantile(s[sel], r); return d.bad.values[sel][acc].mean()
        w = min((0, .25, .5, 1), key=lambda w: np.mean([wa(sc - w * prob, tr, r) for r in (.1, .2, .3)]))
        for r in (.1, .2, .3):
            for name, s in (("score alone", sc), ("score + image", sc - w * prob)):
                acc = s[te] >= np.quantile(s[te], r)
                for g, b in zip(d.group.values[te][acc], d.bad.values[te][acc]):
                    out.append(dict(r=r, how=name, group=g, bad=b, w=w))
    o = pd.DataFrame(out)
    for r in (.1, .2, .3):
        a = o[(o.r == r) & (o.how == "score alone")].groupby("group").bad.agg(["sum", "count"])
        b = o[(o.r == r) & (o.how == "score + image")].groupby("group").bad.agg(["sum", "count"])
        gs = a.index.union(b.index); a, b = a.reindex(gs).fillna(0), b.reindex(gs).fillna(0)
        diff = []
        for s in range(1000):
            i = np.random.default_rng(s).choice(len(gs), len(gs))
            diff.append(b["sum"].values[i].sum() / b["count"].values[i].sum() - a["sum"].values[i].sum() / a["count"].values[i].sum())
        rows.append(dict(dataset=ds, setting=setting, reviewed=r, wrong_accept_score=a["sum"].sum() / a["count"].sum(),
                         wrong_accept_with_image=b["sum"].sum() / b["count"].sum(), diff_lo=np.percentile(diff, 2.5), diff_hi=np.percentile(diff, 97.5),
                         weights_chosen=",".join(map(str, sorted(set(o.w))))))
print(f"### R6: wrong accepts, {design} score alone against score plus image problems\n")
print(pd.DataFrame(rows).round(3).to_markdown(index=False))
