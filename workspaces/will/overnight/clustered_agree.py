# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-image", "tifffile"]
# ///
"""Reserve list 5, idea 5 of docs/notes/2026-12-15-label-free-evaluation-techniques.md: agreement that does not count near-copies
several times. Known failure (notes/failures.md): when most masks come from one kind of model, agreement distrusts the odd one out.
Clustered agreement: link masks whose Dice with each other is >= T (average linkage), then a mask's score = mean over the OTHER clusters
of its median Dice with that cluster's members (its own near-copies do not vote). T chosen on nothing: 0.9 and 0.95 both reported.
Compared with plain median agreement on the same loop masks (vesicles, placenta, SynapseNet, MitoEM): spot (AUROC worst quarter) and
pick (quality lost). Truth: vote of the given candidates (vesicles, placenta), real labels (SynapseNet, MitoEM)."""
import os, sys
import numpy as np, pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "design"))
import build_tables as B  # noqa
from compare import auroc  # noqa

rows = []
for c, v in sorted(B.T1.items()):
    if v["part"] != "loop" or v["dataset"] not in ("ves", "pla", "syn", "mito"): continue
    img, masks, truth, *_ = B.vol_case(c)
    if len(masks) < 4: continue
    ms = [m["m"] > 0 for m in masks]; t = truth > 0; n = len(ms)
    D = np.ones((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            D[i, j] = D[j, i] = 2 * (ms[i] & ms[j]).sum() / (ms[i].sum() + ms[j].sum() + 1e-9)
    q = [2 * (m & t).sum() / (m.sum() + t.sum() + 1e-9) for m in ms]
    plain = [np.median([D[i, j] for j in range(n) if j != i]) for i in range(n)]
    out = dict()
    for T in (0.9, 0.95):
        lab = fcluster(linkage(1 - D[np.triu_indices(n, 1)], "average"), 1 - T, "distance")
        sc = []
        for i in range(n):
            others = [np.median([D[i, j] for j in np.flatnonzero(lab == k)]) for k in np.unique(lab) if k != lab[i]]
            sc.append(np.mean(others) if others else plain[i])
        out[T] = (sc, len(np.unique(lab)))
    for i in range(n):
        rows.append(dict(dataset=v["dataset"], case=c, recipe=masks[i]["recipe"], q=q[i], plain=plain[i], clus90=out[0.9][0][i], clus95=out[0.95][0][i],
                         n_clusters90=out[0.9][1], n_clusters95=out[0.95][1]))
    print(c, flush=True)
r = pd.DataFrame(rows); r.to_csv(os.path.join(HERE, "design/out/clustered_agree_rows.csv"), index=False)
res = []
for ds, g in r.groupby("dataset"):
    cut = g.q.quantile(.25)
    for s in ("plain", "clus90", "clus95"):
        lost = g.groupby("case").apply(lambda x: x.q.max() - x.q.iloc[int(np.argmax(x[s].values))], include_groups=False).mean()
        res.append(dict(dataset=ds, score=s, spot_auroc=auroc(g[s].values, (g.q < cut).values), pick_lost=lost, clusters90=g.n_clusters90.mean(), clusters95=g.n_clusters95.mean()))
print(pd.DataFrame(res).round(4).to_string(index=False))
