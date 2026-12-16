# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas"]
# ///
"""Images stream in: which waiting one should a person see next? Plan: PLAN.md, round 2. Run from the repo root: uv run workspaces/yoel/lab-learns/stream.py"""
import numpy as np
from learns import load, cut_of
RULES = ("arrival", "worst", "middle", "middle, then worst", "middle, then below the limit"); DRAWS = 200

def next_one(rule, wait, s, asked, said, cut, here):
    """The image to show now, of those that wait. Called each time the person is free, so nothing has to be kept in order."""
    w = np.array(wait)
    if rule == "arrival": return wait[0]
    if rule == "worst" or (rule == "middle, then worst" and np.isfinite(cut)): return w[s[w].argmin()]
    if rule == "middle, then below the limit" and np.isfinite(cut): return w[s[w].argmax()]  # what waits is below the limit already
    g, b = [s[i] for i in asked if not said[i]], [s[i] for i in asked if said[i]]
    at = (np.mean(g) + np.mean(b)) / 2 if g and b else np.median(s[:here]) if not asked else (min(g) if g else max(b))
    return w[np.abs(s[w] - at).argmin()]

def stream(s, bad, rule, every, e, rng):
    N = len(s); said = bad ^ (rng.random(N) < e); asked, cut, queue, back, out, seen = [], np.inf, [], 0, set(), {}
    t = 0
    while True:
        if t < N: t += 1
        else: t += every  # nothing arrives any more, only the person's time passes
        here = min(t, N); left = [i for i in range(here) if i not in seen]; wait = [i for i in left if s[i] < cut]; out |= {i for i in left if s[i] >= cut}
        if t <= N: queue.append(len(wait))
        if (t % every == 0 or t > N) and wait:
            i = int(next_one(rule, wait, s, asked, said, cut, here)); asked.append(i); seen[i] = t; cut = cut_of(s[asked], said[asked], True)
            gone = {j for j in out if j not in seen and s[j] < cut}; back += len(gone); out -= gone
        elif t > N: break
    acc = [i for i in range(N) if i not in seen]; late = [seen[i] - i - 1 for i in seen if bad[i]]
    return np.mean(queue) / N, len(asked) / N, len(acc), bad[acc].sum(), back / N, np.mean(late) / N if late else np.nan

if __name__ == "__main__":
    q = lambda x: f"{np.nanquantile(x, .025):.0%} to {np.nanquantile(x, .975):.0%}"
    for case in ("random", "bad ones late"):
        print(f"\n## Arrival: {case}. All shares are of the whole stream; after the slash the 95% interval of the difference with 'arrival'\n\n| set | 1 answer for | next | waiting on average | answers needed | bad among accepted | taken back | a bad mask waits |\n|---|---|---|---|---|---|---|---|")
        for d, k in (("design_outside", "synapse"), ("design_mito", "mito"), ("design", "vesicle"), ("design", "placenta")):
            g = load(d); g = g[(g.dataset == k) & (g.source == "track1")]; g = g[g.part.isin(["loop", "sealed"])] if d == "design" else g
            line = {"vesicle": .797, "placenta": .835}.get(k, g.true_quality.quantile(.25)); S = g.pivot(index="case", columns="recipe", values="one"); B = g.pivot(index="case", columns="recipe", values="true_quality"); Q = B < line
            for every in ((2, 4) if case == "random" else (4,)):
                T = np.zeros((DRAWS, len(RULES), 6)); n = len(S)
                for t in range(DRAWS):
                    rng = np.random.default_rng(t); ix = rng.choice(n, n); jit = 1e-7 * rng.random(n)
                    for j, rule in enumerate(RULES):
                        X = []
                        for r in S:
                            s, b, v = S[r].values[ix] + jit, Q[r].values[ix], B[r].values[ix]
                            if case != "random": o = np.argsort(-(v.argsort().argsort() / n + np.random.default_rng(t).normal(0, .2, n))); s, b = s[o], b[o]
                            X.append(stream(s, b, rule, every, .1, np.random.default_rng(t + 1000)))
                        X = np.array(X, float); T[t, j] = [X[:, 0].mean(), X[:, 1].mean(), X[:, 3].sum() / max(X[:, 2].sum(), 1), X[:, 4].mean(), np.nanmean(X[:, 5]), 0]
                for j, rule in enumerate(RULES):
                    D = T[:, j] - T[:, 0]; c = [f"{np.nanmean(T[:, j, m]):.0%}" + (f" / {q(D[:, m])}" if j and m in (0, 1, 2) else "") for m in range(5)]
                    print(f"| {k} | {every} arrivals | {rule} | " + " | ".join(c) + " |", flush=True)
