# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E33 (test queue: does the shipped judge's first mask stay close to the best on real model masks?). From the E22 (3D) and E23b (lamella) caches of the
shipped judge: truth lost by its first mask against the best mask in the draw (vote Dice for 3D on loop + sealed; real-label Dice on labelled volumes apart;
share of pixels equal to the corrected mask for lamella), against a random pick (expected loss), and the share of draws where it picks the best.
Each volume or milling sequence counted once; 95% by redrawing them.
usage (repo root): uv run workspaces/will/dayrun/e33/first_mask.py -> e33/report_e33.md"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402
SP = json.load(open(f"{E.REPO}/shared/splits/lamella_split.json")); SEQ = {i: c["cluster_id"] for c in SP["clusters"] for i in c["ids"]}
Q = E.truth_table().set_index("mask_id"); R = []
for f in glob.glob(f"{E.DW}/e22/*.json"):
    d = json.load(open(f))
    if d["part"] == "labelled": continue
    for r in d["rows"]:
        if len(r["ids"]) < 2: continue
        q = np.array([Q.quality[k] for k in r["ids"]]); t = q[r["ids"].index(r["top"])]
        R.append(dict(ds=d["dataset"], unit=d["case"], config=r["config"], lost=q.max() - t, rand=q.max() - q.mean(), best=t >= q.max() - 1e-9))
for f in glob.glob(f"{E.DW}/e23b/*.json"):
    d = json.load(open(f)); acc = d["acc"]
    for r in d["rows"]:
        if len(r["ids"]) < 2: continue
        q = np.array([acc[k] for k in r["ids"]]); t = acc[r["top"]]
        R.append(dict(ds="lamella", unit=SEQ[d["image"]], config=r["config"], lost=q.max() - t, rand=q.max() - q.mean(), best=t >= q.max() - 1e-12))
R = pd.DataFrame(R); out = ["# E33: truth lost by the shipped judge's first mask against the best in the draw (real model masks; truth = vote for 3D, corrected mask for lamella)", "",
                            "| dataset | draw | draws (units) | lost by the first mask | lost by a random pick | first is the best |", "|---|---|---|---|---|---|"]
for (ds, cfg), g in R.groupby(["ds", "config"]):
    u = g.groupby("unit")[["lost", "rand", "best"]].mean(); rng = np.random.default_rng(0)
    bs = [u.iloc[rng.integers(0, len(u), len(u))].lost.mean() for _ in range(1000)]
    fmt = (lambda x: f"{x:.4f}") if ds == "lamella" else (lambda x: f"{x:.3f}")
    out.append(f"| {ds} | {cfg} | {len(g)} ({len(u)}) | {fmt(u.lost.mean())} ({fmt(np.quantile(bs, .025))} to {fmt(np.quantile(bs, .975))}) | {fmt(u.rand.mean())} | {u.best.mean():.0%} |")
out += ["", "Lamella values are shares of pixels (0.0010 = 0.1% of the image); 3D values are Dice. Units: volumes (3D) or milling sequences (lamella)."]
txt = "\n".join(out); open(os.path.join(HERE, "report_e33.md"), "w").write(txt); print(txt)
