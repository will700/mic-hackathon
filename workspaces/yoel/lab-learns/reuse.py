# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas"]
# ///
"""Added after the series result was seen: what does it save? Biggest series first, ask about k images of it, and if the answers are the same let them count for the rest of the series. Different answers: ask about all.
Run from the repo root: uv run workspaces/yoel/lab-learns/reuse.py"""
import numpy as np, pandas as pd
from learns import load
from reuse_run import run
q = lambda x: f"{np.nanquantile(x, .025):.0%} to {np.nanquantile(x, .975):.0%}"
m = load("design"); m = m[m.dataset == "lamella"]

print("| masks | series asked about | same answer needed on | person wrong | images asked | accepted unseen | bad among those | series mixed up: bad | sent back unseen | good among those |\n|---|---|---|---|---|---|---|---|---|---|")
for name, g in (("3 given models, each alone", m[m.source != "track1"]), ("8 own models, each alone", m[m.source == "track1"]), ("3 given, the first by agreement", m[m.source != "track1"])):
    g = g.assign(bad=g.true_quality < g.true_quality.quantile(.25), who=g.source + g.recipe)
    if "first" in name: g = g.loc[g.dropna(subset=["agree"]).groupby("case").agree.idxmax()].assign(who="first")
    for most in (10, 42):
        for k in (1, 2):
            for e in (0, .1, .2):
                rng = np.random.default_rng(0); S = g.group.unique(); R, L = [], []
                W = {w: {s: y.bad.values for s, y in x.groupby("group")} for w, x in g.groupby("who")}
                for t in range(400):
                    ss = rng.choice(S, len(S)); a = np.zeros(5); l = np.zeros(5)
                    for w in W.values():
                        H = [w[s] for s in ss if s in w]; a += run(H, k, e, most, rng); al = rng.permutation(np.concatenate(H)); cut = np.cumsum([len(h) for h in H])[:-1]; l += run(np.split(al, cut), k, e, most, rng)
                    tot = sum(len(h) for w in W.values() for h in [w[s] for s in ss if s in w]); R.append([a[0] / tot, a[1] / tot, a[2] / max(a[1], 1), a[3] / tot, a[4] / max(a[3], 1)]); L.append(l[2] / max(l[1], 1))
                R = np.array(R); print(f"| {name} ({g.bad.mean():.0%} bad) | {'10 biggest' if most == 10 else 'all'} | {k} | {e:.0%} | {R[:, 0].mean():.0%} | {R[:, 1].mean():.0%} ({q(R[:, 1])}) | {R[:, 2].mean():.0%} ({q(R[:, 2])}) | {np.mean(L):.0%} | {R[:, 3].mean():.0%} | {R[:, 4].mean():.0%} |", flush=True)
