# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "pandas", "tifffile", "imagecodecs", "scikit-learn", "scikit-image"]
# ///
"""The real lamella setup: 4 masks per image (3 models + the human-corrected one), slots shuffled. Does each method put the corrected mask first?
Will's overnight judge runs unchanged. The other rows are saved scores from his 15 Dec sweep. 132 dev images, 42 milling sequences, nothing tuned.
Run from the repo root: uv run workspaces/yoel/given-masks/judge_on_given_lamella.py"""
import csv, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, tifffile
R = Path(__file__).resolve().parents[3]; D = R / "data/fibsem"; sys.path.insert(0, str(R / "workspaces/will/overnight/judge"))
sp = json.load(open(R / "shared/splits/lamella_split.json")); DEV = sorted(sp["dev"]); CL = {i: c["cluster_id"] for c in sp["clusters"] for i in c["ids"]}
rows = {r["image_id"]: r for r in csv.DictReader(open(D / "data.csv"))}; key = {r["image_id"]: r for r in csv.DictReader(open(D / "key.csv"))}

def run(i):
    from overnight_judge import overnight_judge as judge
    pm = np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4); slots = np.array(list("ABCD"))[pm]   # same order as the saved scores
    out = judge(tifffile.imread(D / rows[i]["image"]), [tifffile.imread(D / rows[i]["label_" + s]) for s in slots], "lamella")
    return [m["rank_score"] for m in out["masks"]], int(np.flatnonzero([key[i][s] == "proofread" for s in slots])[0]), out["verdict"]["balanced"]

if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: Z = list(ex.map(run, DEV))
    P = np.array([z[1] for z in Z]); S = json.load(open(R / "workspaces/will/sweep-lamella/scores.json")); c = np.array([CL[i] for i in DEV]); u = np.unique(c)
    X = {"overnight judge, unchanged": np.array([z[0] for z in Z])}
    for n, l in (("agree_pixels", "plain agreement"), ("energy_l1", "image fit + short border (energy_l1)")): X[l] = np.array([S[n][i] for i in DEV], float)
    g = np.random.default_rng(0).integers(0, len(u), (4000, len(u)))
    print(f"{len(DEV)} images, {len(u)} sequences; luck 25%\n{'':40s} per image | each sequence once [95%]")
    for n, s in X.items():
        top = s == s.max(1, keepdims=True); hit = top[np.arange(len(P)), P] / top.sum(1)                   # ties share the point
        per = np.array([hit[c == k].mean() for k in u]); lo, hi = np.quantile(per[g].mean(1), [.025, .975])
        print(f"{n:40s} {hit.mean():8.1%} | {per.mean():.1%} [{lo:.0%}, {hi:.0%}]")
    v = [z[2] for z in Z]; print("judge's balanced verdict:", {k: v.count(k) for k in set(v)})
