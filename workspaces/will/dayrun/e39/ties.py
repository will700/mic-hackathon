# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E39 (test queue, expert review P0): ties in the shipped vesicle order (median overlap with the 7 others often equals a value two masks share).
For each tied pair (E26 cache = the shipped judge on all given masks, = the draft CSV order), which tie-break picks the better mask: file name (now),
mean overlap with the others, or the reference overlap (e3sub_ens1_dice)? Truth: Dice with the vote of the other given masks (fair leave-one-out; loop + sealed);
labelled volumes: real-label Dice (looked at once). Also the Spearman of the whole order inside each volume before and after.
usage (repo root): uv run workspaces/will/dayrun/e39/ties.py -> e39/report_e39.md"""
import glob, json, os, sys
import numpy as np, pandas as pd, tifffile
from scipy.stats import spearmanr
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402
D = f"{E.REPO}/data/cryoet/CryoET_Synaptic_Vesicle"; LOO = E.loo_quality(); X = E.load_checks()["e3sub_ens1_dice"]; Q = E.truth_table().set_index("mask_id")
rows, orders = [], []
for f in sorted(glob.glob(f"{E.DW}/e26/CryoET*.json")):
    d = json.load(open(f)); c = d["case"]; files = d["files"]; s = np.array(d["scores"]); n = len(files)
    ids = [f"{c}/given_{x.split('_pred_')[1][:-4]}" for x in files]; part = Q.part.get(ids[0])
    ms = [tifffile.imread(f"{D}/segmentations/{x}") > 0 for x in files]
    P = np.array([[2 * (a & b).sum() / max(a.sum() + b.sum(), 1) if i != j else np.nan for j, b in enumerate(ms)] for i, a in enumerate(ms)])
    mean = np.nanmean(P, 1); ref = np.array([X.get(k, np.nan) for k in ids])
    truth = np.array(d["real"]) if part == "labelled" else np.array([LOO.get(k, np.nan) for k in ids])
    u, cnt = np.unique(np.round(s, 12), return_counts=True)
    for v in u[cnt > 1]:
        ix = np.flatnonzero(np.round(s, 12) == v)
        if len(ix) != 2: continue
        a, b = ix; better = a if truth[a] > truth[b] else b
        rows.append(dict(case=c, part=part, now=a == better, mean=(a if mean[a] >= mean[b] else b) == better, ref=(a if ref[a] >= ref[b] else b) == better, gap=abs(truth[a] - truth[b])))
    for name, key in (("now", np.zeros(n)), ("mean", mean), ("ref", ref)):
        o = np.lexsort((-key, -np.round(s, 12))) if name != "now" else np.argsort(-s, kind="stable")
        rank = np.empty(n); rank[o] = np.arange(n)
        orders.append(dict(case=c, part=part, rule=name, rho=spearmanr(-rank, truth)[0]))
R = pd.DataFrame(rows); O = pd.DataFrame(orders)
out = ["# E39: tie-breaks in the shipped vesicle order (all given masks)", "", f"Tied pairs: {len(R)} in {R.case.nunique()} of 47 volumes; truth gap inside a pair: median {R.gap.median():.3f}.", "",
       "| truth | pairs | file name (now) picks the better | mean overlap | reference |", "|---|---|---|---|---|"]
for lab, g in R.groupby(R.part == "labelled"):
    out.append(f"| {'real label (5 labelled, once)' if lab else 'leave-one-out vote (loop + sealed)'} | {len(g)} | {g.now.mean():.0%} | {g['mean'].mean():.0%} | {g.ref.mean():.0%} |")
out += ["", "| truth | order inside a volume: file name (now) | mean overlap | reference |", "|---|---|---|---|"]
for lab, g in O.groupby(O.part == "labelled"):
    m = g.groupby("rule").rho.mean(); out.append(f"| {'real label' if lab else 'leave-one-out vote'} | {m['now']:.3f} | {m['mean']:.3f} | {m['ref']:.3f} |")
txt = "\n".join(out); open(os.path.join(HERE, "report_e39.md"), "w").write(txt); print(txt)
