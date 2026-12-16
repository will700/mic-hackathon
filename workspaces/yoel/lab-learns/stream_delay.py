# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas"]
# ///
"""Error bars for the main comparison of stream.py: worst first and middle against arrival order, 1 answer for 4 arrivals, random arrival. How much longer bad masks wait, and answers needed.
Run from the repo root: uv run workspaces/yoel/lab-learns/stream_delay.py"""
import numpy as np
from learns import load
from stream import stream
q = lambda x: f"{np.nanmean(x):.2f} ({np.nanquantile(x, .025):.2f} to {np.nanquantile(x, .975):.2f})"
print("| set | a bad mask waits: worst / arrival | middle / arrival | answers: worst minus arrival | streams in which worst needs fewer or as many |\n|---|---|---|---|---|")
for d, k in (("design_outside", "synapse"), ("design_mito", "mito"), ("design", "vesicle"), ("design", "placenta")):
    g = load(d); g = g[(g.dataset == k) & (g.source == "track1")]; g = g[g.part.isin(["loop", "sealed"])] if d == "design" else g
    line = {"vesicle": .797, "placenta": .835}.get(k, g.true_quality.quantile(.25)); P = g.pivot(index="case", columns="recipe", values="one"); Q = g.pivot(index="case", columns="recipe", values="true_quality") < line; R = []
    for t in range(200):
        rng = np.random.default_rng(t); ix = rng.choice(len(P), len(P)); j = 1e-7 * rng.random(len(P))
        X = np.array([[stream(P[r].values[ix] + j, Q[r].values[ix], u, 4, .1, np.random.default_rng(t + 1000)) for r in P] for u in ("worst", "arrival", "middle")], float); w = np.nanmean(X[..., 5], 1); a = X[..., 1].mean(1)
        R.append((w[0] / w[1], w[2] / w[1], a[0] - a[1]))
    R = np.array(R); print(f"| {k} | {q(R[:, 0])} | {q(R[:, 1])} | {q(R[:, 2])} | {(R[:, 2] <= 0).mean():.0%} |", flush=True)
