# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "tabulate"]
# ///
"""The heavy yardstick against the simple one-mask judge, on the same loop masks (one mask, spot the worst quarter, AUROC with an
interval from redrawing volumes). Neural scores: out/neural_scores.csv (neural_yard.py)."""
import numpy as np, pandas as pd
import compare as K

N = pd.read_csv(K.D / "out/neural_scores.csv")
rows = []
for d, name in ((K.D, None), (K.D.parent / "design_outside", "synapse")):
    M = pd.read_csv(d / "masks.csv.gz").merge(pd.read_csv(d / "cases.csv.gz")[["case", "dataset", "part"]], on="case")
    Dd = pd.read_csv(d / "designs.csv.gz")
    for ds in (["vesicle", "placenta"] if name is None else ["synapse"]):
        m = M[(M.dataset == ds) & (M.part == "loop")].set_index("mask_id")
        cut = m.true_quality.quantile(.25)
        ns = N.set_index("mask_id").score.reindex(m.index)
        for lab, s in [("neural (image + one mask)", ns)] + [(des, Dd[(Dd.design == des) & (Dd.job == "spot") & (Dd.setting == "zero")].set_index("mask_id").score.reindex(m.index))
                                                         for des in ("flat", "by_job", "one_check", "image_average")]:
            ok = s.notna(); a = K.auroc(s[ok].values, (m.true_quality < cut)[ok].values)
            g = m.case[ok].values; ug = np.unique(g); idx = {u: np.flatnonzero(g == u) for u in ug}
            bs = []
            for b in range(500):
                ii = np.concatenate([idx[u] for u in np.random.default_rng(b).choice(ug, len(ug))])
                bs.append(K.auroc(s[ok].values[ii], (m.true_quality < cut)[ok].values[ii]))
            rows.append(dict(dataset=ds, judge=lab, auroc=a, lo=np.nanpercentile(bs, 2.5), hi=np.nanpercentile(bs, 97.5), n_masks=int(ok.sum()), n_volumes=len(ug)))
print("### The heavy yardstick: one mask, spot the worst quarter (loop masks, out-of-fold)\n")
print(pd.DataFrame(rows).round(3).to_markdown(index=False))
