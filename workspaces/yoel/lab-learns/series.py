# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas"]
# ///
"""Question 3 of PLAN.md (lamella: does the answer on one image of a milling series say something about the next?), and error bars for questions 1 and 2.
Run from the repo root: uv run workspaces/yoel/lab-learns/series.py"""
import numpy as np, pandas as pd
from learns import load, play
rng = np.random.default_rng(0); q = lambda x: f"{np.nanquantile(x, .025):.0%} to {np.nanquantile(x, .975):.0%}"

def pairs(g):
    """For every image: after a good / a bad answer on another image of its series, how often is it bad? Each series counts once."""
    out = []
    for s, x in g.groupby("group"):
        b = x.bad.values; n = len(b)
        if n > 1: out.append((s, n, b.sum() * (b.sum() - 1), b.sum() * (n - b.sum()), (n - b.sum()) * (n - b.sum() - 1)))  # bad-bad, good-bad, good-good (ordered pairs)
    p = pd.DataFrame(out, columns=["s", "n", "bb", "gb", "gg"]); w = 1 / (p.n * (p.n - 1)); return p.assign(bb=p.bb * w, gb=p.gb * w, gg=p.gg * w)

m = load("design"); m = m[m.dataset == "lamella"]; print("sources", m.groupby(["source", "recipe"]).size().to_dict())
z = m.drop_duplicates("case").groupby("group").size(); print(f"{len(z)} series, {(z > 1).sum()} with more than one image, sizes {sorted(z.values, reverse=True)}\n")
print("| masks | bad | after a good answer in the series | after a bad answer | series mixed up (luck) good / bad |\n|---|---|---|---|---|")
for name, g in [(f"{s} {r}", x) for (s, r), x in m.groupby(["source", "recipe"])] + [("ALL own models", m[m.source == "track1"]), ("ALL given models", m[m.source != "track1"])]:
    line = m[m.source == g.source.iloc[0]].true_quality.quantile(.25); g = g.assign(bad=g.true_quality < line)
    def both(g):
        p = pd.concat([pairs(x) for _, x in g.groupby("recipe")]); return p, p.gb.sum() / (p.gb + p.gg).sum(), p.bb.sum() / max((p.gb + p.bb).sum(), 1e-9)
    p, a, b = both(g); ss = p.s.unique(); B = []
    for _ in range(1000):
        c = pd.Series(rng.choice(ss, len(ss))).value_counts(); w = p.s.map(c).fillna(0); B.append(((w * p.gb).sum() / (w * (p.gb + p.gg)).sum(), (w * p.bb).sum() / max((w * (p.gb + p.bb)).sum(), 1e-9)))
    B = np.array(B); L = []
    for _ in range(20): L.append(both(g.assign(bad=g.groupby("recipe").bad.transform(lambda v: rng.permutation(v.values))))[1:])
    L = np.mean(L, 0); print(f"| {name} | {g.bad.mean():.0%} | {a:.0%} ({q(B[:, 0])}) | {b:.0%} ({q(B[:, 1])}) | {L[0]:.0%} / {L[1]:.0%} |")

print("\nError bars: volumes redrawn 200 times, 10 plays each, all labs of a set together, careful limit, person wrong on 10%. Share accepted / bad among them\n")
print("| set | checks | worst first | random | middle | middle minus worst first, accepted | middle minus random, bad |\n|---|---|---|---|---|---|---|")
for d, k in (("design_outside", "synapse"), ("design_mito", "mito"), ("design", "vesicle"), ("design", "placenta")):
    g = load(d); g = g[(g.dataset == k) & (g.source == "track1")]; g = g[g.part.isin(["loop", "sealed"])] if d == "design" else g
    line = {"vesicle": .797, "placenta": .835}.get(k, g.true_quality.quantile(.25)); S = g.pivot(index="case", columns="recipe", values="one"); Q = g.pivot(index="case", columns="recipe", values="true_quality") < line
    for n in (5, 10, 15):
        if n > .75 * len(S): continue
        T = np.zeros((200, 3, 3))
        for t in range(200):
            ix = rng.choice(len(S), len(S))
            for r in S:
                for j, o in enumerate(("worst first", "random", "middle")):
                    for _ in range(10): T[t, j] += play(S[r].values[ix] + 1e-7 * rng.random(len(ix)), Q[r].values[ix], n, o, .1, True, rng)
        A, D = T[..., 0] / (10 * S.shape[1]), T[..., 2] / np.maximum(T[..., 1], 1)
        print(f"| {k} | {n} | " + " | ".join(f"{A[:, j].mean():.0%} ({q(A[:, j])}) / {D[:, j].mean():.0%} ({q(D[:, j])})" for j in range(3)) + f" | {(A[:, 2] - A[:, 0]).mean():+.0%} ({q(A[:, 2] - A[:, 0])}) | {(D[:, 2] - D[:, 1]).mean():+.0%} ({q(D[:, 2] - D[:, 1])}) |", flush=True)
