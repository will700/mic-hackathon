# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "tabulate"]
# ///
"""Track 6 / question 8: where should the expert look first? Regions (blocks touching a mask border) are sent to review
in order of a map; the reviewer fixes them, so the mask improves by the wrong pixels in them. Share of the mask's
wrong pixels fixed at 5, 10 and 20% of the image area. Loop masks, several other masks unless stated.
Orders: random near borders, closest to the border, disagreement, darkness, disagreement or darkness, one-mask maps only.
Each mask counts once inside its group; groups (sequences, volumes) count once; datasets weigh the same.
"""
import numpy as np, pandas as pd
import compare as K

C, M, _ = K.load("loop")
_full = K.D.parent.parent.parent.parent / "data/_work/overnight/regions_full.csv.gz"
G = pd.read_csv(_full if _full.exists() else K.D / "regions.csv.gz")  # full table on the workstation; git holds a 25% 3D sample
G = G[G.mask_id.isin(M.mask_id)].merge(M[["mask_id", "dataset", "group", "n_pixels", "n_wrong"]], on="mask_id")
G = G[G.n_wrong > 0]
G["w"] = G.wrong_share * G.pixels
for c in [c for c in G if c.startswith("t_")]:
    G["n" + c[1:]] = G[c] / (G.groupby("dataset")[c].transform(lambda x: np.nanpercentile(x, 95)) + 1e-9)
rng = np.random.default_rng(0)
G["_rand"] = rng.random(len(G))
one = [c for c in ("n_fit_edge", "n_fit_self", "n_cond_dark", "n_shape_frag", "n_shape_zjump") if c in G]
orders = {
    "random near borders": G._rand,
    "closest to the border": -G.border_distance + 1e-6 * G._rand,
    "disagreement": G.get("n_agree_median"),
    "darkness": G.get("n_cond_dark"),
    "disagreement or darkness": np.fmax(G.get("n_agree_median"), G.get("n_cond_dark")),
    "one-mask maps (no other masks)": G[one].mean(1),
    "all maps": G[[c for c in G if c.startswith("n_")]].mean(1),
}
rows = []
for name, s in orders.items():
    if s is None: continue
    g = G.assign(s=np.nan_to_num(s.values, nan=-1) + 1e-9 * G._rand).sort_values(["mask_id", "s"], ascending=[True, False])
    g["cum"] = g.groupby("mask_id").pixels.cumsum() / g.n_pixels
    g["cw"] = g.groupby("mask_id").w.cumsum() / g.n_wrong
    for budget in (0.05, 0.10, 0.20):
        per = g[g.cum <= budget].groupby("mask_id").cw.max().reindex(g.mask_id.unique()).fillna(0)
        mm = M.set_index("mask_id").loc[per.index]
        byg = per.groupby([mm.dataset.values, mm.group.values]).mean()
        for ds, v in byg.groupby(level=0):
            rows.append(dict(order=name, budget=budget, dataset=ds, fixed=v.mean()))
r = pd.DataFrame(rows).pivot_table(index=["order"], columns=["dataset", "budget"], values="fixed")
print("### Share of wrong pixels fixed by reviewing the first 5 / 10 / 20% of the area\n")
print(r.round(3).to_markdown())
