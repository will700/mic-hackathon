# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-image", "tifffile", "tabulate"]
# ///
"""Track 6 repair measurement (Will's idea, for the 09:00 decision on repair), 3D loop volumes and SynapseNet loop volumes.
Per volume, Dice against the truth (vote of the given candidates; real labels for SynapseNet) of: the judge's pick (one agreement check,
out-of-fold), the best single mask (needs the truth: a ceiling), a plain majority vote of our masks, and a vote weighted by the judge's
scores. Measures, does not build, a repair feature."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_tables as B  # noqa

rows = []
for D in ("design", "design_outside"):
    Dd = pd.read_csv(os.path.join(HERE, D, "designs.csv.gz"))
    sc = Dd[(Dd.design == "one_check") & (Dd.job == "pick") & (Dd.setting == "many")].set_index("mask_id").score
    C = pd.read_csv(os.path.join(HERE, D, "cases.csv.gz"))
    for c in C[(C.part == "loop") & (C.dataset != "lamella")].case:
        img, masks, truth, *_ = B.vol_case(c)
        t = truth > 0; dice = lambda a: 2 * (a & t).sum() / (a.sum() + t.sum() + 1e-9)
        ms = {m["mask_id"]: m["m"] > 0 for m in masks}
        s = sc.reindex(list(ms)).fillna(sc.min()).values
        pick = list(ms)[int(np.argmax(s))]
        vote = np.mean(list(ms.values()), 0) >= 0.5
        w = np.exp((s - s.max()) * 3); wvote = sum(wi * m for wi, m in zip(w, ms.values())) / w.sum() >= 0.5
        rows.append(dict(dataset=C.set_index("case").dataset[c], case=c, pick=dice(ms[pick]), best=max(dice(m) for m in ms.values()),
                         vote=dice(vote), weighted_vote=dice(wvote)))
r = pd.DataFrame(rows); r.to_csv(os.path.join(HERE, "design", "out", "repair_rows.csv"), index=False); out = r.groupby("dataset")[["pick", "best", "vote", "weighted_vote"]].mean()
out["vote_minus_pick"] = (r.vote - r.pick).groupby(r.dataset).mean(); out["n"] = r.groupby("dataset").size()
print(out.round(3).to_markdown())
