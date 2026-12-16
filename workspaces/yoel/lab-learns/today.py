# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas"]
# ///
"""The images the app sends to a person today (balanced, 3 given masks): how many could one answer for each series settle? Needs data/_work/review_order/picks.json
(../review-order/picks.py). Run from the repo root: uv run workspaces/yoel/lab-learns/today.py"""
import json
import numpy as np, pandas as pd
from learns import load
from reuse_run import run
K = json.load(open("data/_work/review_order/picks.json")); line = json.load(open("workspaces/will/overnight/judge/params_lamella.json"))["bad_below_accuracy"]
def bad(c):  # from the pictures, as the masks are in another order for each image (cache.py shuffles them)
    z = np.load(f"data/_work/review_order/cache/{c}.npz"); return (z["m"][K[c]["best"]] == z["t"]).mean() < line
m = load("design"); m = m[m.dataset == "lamella"].drop_duplicates("case")[["case", "group"]]; m = m.assign(bad=m.case.map(bad), verdict=m.case.map(lambda c: K[c]["verdict"]))
print(f"line {line}", m.groupby("verdict").bad.agg(["size", "sum"]).to_dict("index"))
g = m[m.verdict == "review"]; G = {s: x.bad.values for s, x in g.groupby("group")}; print(f"{len(g)} images to a person, {g.bad.sum()} bad, from {len(G)} series:", sorted([(len(b), int(b.sum())) for b in G.values()], reverse=True))
q = lambda x: f"{np.nanquantile(x, .025):.0f} to {np.nanquantile(x, .975):.0f}"
print("\n| same answer needed on | person wrong | images opened | accepted unseen | bad among those | sent back unseen | good among those |\n|---|---|---|---|---|---|---|")
for k in (1, 2):
    for e in (0, .1, .2):
        rng = np.random.default_rng(0); R = np.array([run(list(G.values()), k, e, 99, rng) for _ in range(4000)]); S = list(G)
        B = np.array([run([G[s] for s in rng.choice(S, len(S))], k, e, 99, rng) for _ in range(2000)])
        print(f"| {k} | {e:.0%} | {R[:, 0].mean():.0f} of {len(g)} | {R[:, 1].mean():.1f} | {R[:, 2].mean():.1f} (series redrawn {q(B[:, 2])}) | {R[:, 3].mean():.1f} | {R[:, 4].mean():.1f} |")

print("\nAll 132 images, also those the tool settled. Does the answer on a Review image fit the rest of its series?")
for v in ("accept", "reject"):
    a = [(bool(x), bool(y)) for s, b in m.groupby("group") for x in b.bad[b.verdict == "review"] for y in b.bad[b.verdict == v]]; print(v, {f"review {'bad' if x else 'good'}, {v}ed {'bad' if y else 'good'}": a.count((x, y)) for x in (False, True) for y in (False, True)})
