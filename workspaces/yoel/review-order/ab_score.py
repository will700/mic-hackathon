# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pandas"]
# ///
"""Scores PLAN-3.md: ab_answers.csv beside this file against ab_key.csv (ab.py).   uv run workspaces/yoel/review-order/ab_score.py"""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).parent; N = ["Background", "Platinum", "Lamella", "Crack", "Vacuum"]
k = pd.read_csv(H.parents[2] / "data/_work/review_order/ab_key.csv"); a = pd.read_csv(H / "ab_answers.csv"); rng = np.random.default_rng(0); seqs = k.seq.unique()
m = k.merge(a[a.kind == "material"], on="q"); o = k.merge(a[a.kind == "outline"], on="q"); assert len(m) == len(o) == len(k) and (m.q == o.q).all()
says, others = [N[i] for i in k.says], [N[i] for i in k.others]
pick = {"material": np.where(m.answer == says, "mask", np.where(m.answer == others, "others", "none")), "outline": np.where(o.answer.isin(["A", "B"]), np.where((o.answer == "A") == (o.a_is == "mask"), "mask", "others"), "none")}
want = np.where(k.real, "others", "mask"); right = {n: p == want for n, p in pick.items()}; real = k.real.values
def ci(z): g = [z[(k.seq == s).values].astype(float) for s in seqs]; b = [np.concatenate([g[i] for i in rng.integers(len(g), size=len(g))]).mean() for _ in range(4000)]; return np.quantile(b, [.025, .975]) * 100
for n, p in pick.items(): q = ci(right[n]); print(f"{n:9s} right {right[n].mean():.0%} ({q[0]:.0f} to {q[1]:.0f}%), luck 50% | real mistakes {right[n][real].mean():.0%}, false alarms {right[n][~real].mean():.0%} | picks the mask {np.mean(p == 'mask'):.0%}, the others {np.mean(p == 'others'):.0%}, none {np.mean(p == 'none'):.0%}")
z = right["outline"].astype(float) - right["material"]; q = ci(z); print(f"outline minus material: {100 * z.mean():+.0f} points ({q[0]:+.0f} to {q[1]:+.0f}), {len(seqs)} sequences")
for n, t in (("material", m), ("outline", o)): print(f"{n} by confidence: " + ", ".join(f"{c}: {right[n][(t.confidence == c).values].mean():.0%} of {(t.confidence == c).sum()}" for c in (1, 2, 3) if (t.confidence == c).any()))
both = (pick["material"] == pick["outline"]) & (pick["material"] != "none"); print(f"both questions give the same choice in {both.mean():.0%} of places, then right {right['outline'][both].mean():.0%}")
