# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pandas", "scipy"]
# ///
"""Facts about the places from places.py: how many, how big, how sure the judge is, how many are real mistakes (more than half of the place is wrong).
No order is compared here: what "better" means is for Yoel to say first.   uv run workspaces/yoel/review-order/facts.py"""
import json
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).parent; T = H.parents[2] / "data/_work/review_order"
P, M = pd.read_csv(T / "places.csv"), pd.read_csv(T / "masks.csv")
seq = {i: c["cluster_id"] for c in json.loads((H.parents[2] / "shared/splits/lamella_split.json").read_text())["clusters"] for i in c["ids"]}
P["real"] = P.wrong > P.raw / 2
for D in (P, M): D["seq"] = D.case.map(seq).fillna(D.case)
pct = lambda x: f"{100 * x:.0f}%"
def by_seq(d, col): return d.groupby("seq")[col].mean().mean()
for (o, s), m in M.groupby(["object", "setup"]):
    p = P[(P.object == o) & (P.setup == s)]
    for which, pp, mm in (("best mask", p[p.best], m[m.best]), ("every mask", p, m)):
        print(f"\n== {o}, {s}, {which}: {len(mm)} masks, {mm.seq.nunique()} sequences or volumes")
        n = mm.places
        print(f"places per mask: median {n.median():.0f}, most {n.max()}; none in {(n == 0).sum()}; more than 6 in {(n > 6).sum()}")
        if not len(pp): continue
        print(f"real mistakes: {pct(pp.real.mean())} of {len(pp)} places, per sequence {pct(by_seq(pp, 'real'))}")
        print(f"wrong pixels inside the marks: {pct(mm.marked_wrong.sum() / max(mm.wrong.sum(), 1))}; in the first place by size: {pct(pp.sort_values('size').groupby(['case', 'mask']).wrong.last().sum() / mm.wrong.sum())}")
        b = pd.cut(pp.sure, [0, .5001, .6, .7, .8, .9, .9999, 1.01] if o != "lamella" else [0, .5001, .6667, .9999, 1.01])
        print(pp.groupby(b, observed=True).agg(places=("real", "size"), seqs=("seq", "nunique"), real=("real", "mean"), median_size=("size", "median")).round(2).to_string())
        z = pd.cut(pp["size"], [0, 120, 300, 1000, 1e9])
        print(pp.groupby(z, observed=True).agg(places=("real", "size"), seqs=("seq", "nunique"), real=("real", "mean"), sure=("sure", "mean"), wrong=("wrong", "sum")).round(2).to_string())
        print("size against sureness (Spearman):", round(pp["size"].corr(pp.sure, "spearman"), 2))
    mm = m[m.best]
    if o == "lamella":
        w, c = mm.wrong / mm.pixels, mm.marked / mm.pixels
        print(f"\nimages, best mask: share marked against share wrong {c.corr(w, 'spearman'):.2f}; judge's chance of being fine against share wrong {mm.quality.corr(w, 'spearman'):.2f}")
        print(mm.verdict.value_counts().to_dict(), "| wrong share, median by verdict:", (100 * w).groupby(mm.verdict).median().round(2).to_dict())
        r = mm[mm.verdict == "review"]
        print(f"Review only: {len(r)} images, {r.seq.nunique()} sequences, marked against wrong {(r.marked / r.pixels).corr(r.wrong / r.pixels, 'spearman'):.2f}, places per image {r.places.median():.0f}, without any place {(r.places == 0).sum()}")
        if s.startswith("4"): print("best mask is the corrected one:", (mm['mask'] == 'proofread').sum())

print("\n\n== The finding in short: places on the best mask, 'most others disagree' against 'about half do'")
rng = np.random.default_rng(0)
def ci(d, col):  # each sequence counts once; redraw sequences
    g = d.groupby("seq")[col].mean().values
    return f"{pct(d[col].mean())}, per sequence {pct(g.mean())} ({' to '.join(pct(q) for q in np.quantile([rng.choice(g, len(g)).mean() for _ in range(2000)], [.025, .975]))})"
verdict = M[M.best].set_index(["object", "setup", "case"]).verdict
B = P[P.best].copy(); B["verdict"] = verdict.reindex(pd.MultiIndex.from_frame(B[["object", "setup", "case"]])).values
for (o, s), p in B.groupby(["object", "setup"]):
    cut = .75 if o == "lamella" else .7
    for name, q in (("all", p), ("in Review", p[p.verdict == "review"])):
        hi, lo = q[q.sure > cut], q[q.sure <= cut]
        print(f"{o}, {s}, {name}: sure {len(hi)} places, real {ci(hi, 'real')} | unsure {len(lo)} places, real {ci(lo, 'real')} | wrong pixels in sure places {pct(hi.wrong.sum() / q.wrong.sum())}")
        big, small = q[q["size"] > q["size"].median()], q[q["size"] <= q["size"].median()]
        print(f"     bigger half real {ci(big, 'real')} | smaller half real {ci(small, 'real')} | wrong pixels in bigger half {pct(big.wrong.sum() / q.wrong.sum())}")
        first = q.sort_values("size").groupby("case").last()
        print(f"     the place the app shows first today is real in {ci(first, 'real')}; images with no real place at all: {(q.groupby('case').real.sum() == 0).sum()} of {q.case.nunique()}")
        six = q.sort_values("size", ascending=False).groupby("case").head(6)
        print(f"     left out by the limit of 6: {len(q) - len(six)} places, {int(q.real.sum() - six.real.sum())} of {int(q.real.sum())} real ones")
for s, r in M[M.best & (M.object == "lamella") & (M.verdict == "review")].groupby("setup"):
    w = r.wrong / r.pixels
    for n, v in (("share marked (today's order)", r.marked / r.pixels), ("judge's chance of being fine, lowest first", -r.quality)):
        g = r.assign(v=v, w=w).groupby("seq")[["v", "w"]].mean()
        print(f"Review list, {s}, {len(r)} images: {n} against share wrong {v.corr(w, 'spearman'):.2f}, per sequence {g.v.corr(g.w, 'spearman'):.2f} ({len(g)} sequences)")
