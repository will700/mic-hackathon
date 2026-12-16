# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "tifffile", "imagecodecs"]
# ///
"""E34: lamella pools of only our own models' masks (8 per dev image, each model trained on the other 4 folds; half size): which check picks the best mask?
First mask by agreement (mean share of matching pixels with the others), by agreement after Fred's one-piece rule, against the shipped judge's pick (image fit after
one-piece, from the E23b cache, same draws) and a random pick. Pools: all 8, the same 3 random draws as E23b, the 3 given model masks (given3), and 2 given + 1 own (g2o1). Truth: share of pixels equal to the corrected mask
(full size for the judge's pick as cached; here at half size, the corrected mask taken at half size by the sweep cache). Each milling sequence counted once.
usage (repo root): uv run workspaces/will/dayrun/e34/lam_own_order.py -> e34/report_e34.md"""
import csv, json, os
import numpy as np, pandas as pd
from scipy import ndimage as ndi
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../..")); HERE = os.path.dirname(os.path.abspath(__file__))
W = f"{REPO}/data/_work/overnight/t1/lam"; SP = json.load(open(f"{REPO}/shared/splits/lamella_split.json"))
FOLD = {i: int(f.split("_")[1]) for f, ids in SP["dev_folds"].items() for i in ids}; SEQ = {i: c["cluster_id"] for c in SP["clusters"] for i in c["ids"]}
key = {r["image_id"]: r for r in csv.DictReader(open(f"{REPO}/data/fibsem/key.csv"))}
LREC = ["l_s0", "l_s1", "l_short", "l_small", "l_lowres", "l_8bit", "l_few", "l_noaug"]


def piece(m):
    sz = np.bincount(ndi.label(m == 2)[0].ravel())[1:]; return float(1 - sz.max() / sz.sum()) if len(sz) else 1.0


rows = []
for i in sorted(FOLD):
    z = np.load(f"{REPO}/data/_work/sweep_lamella/{i}.npz"); roles = np.array([key[i][s] for s in "ABCD"])[np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)]
    truth = z["L"][:, int(np.flatnonzero(roles == "proofread")[0])]
    M = {f"{i}/{r}": np.load(f"{W}/{i}__{r}.npz")["label"].ravel() for r in LREC if os.path.exists(f"{W}/_done_{r}_f{FOLD[i]}")}
    e = json.load(open(f"{REPO}/data/_work/dayrun/e23b/{i}.json")); acc = {k: float((m == truth).mean()) for k, m in M.items()}; pc = {k: piece(m.reshape(512, 768)) for k, m in M.items()}
    for k in range(4):
        if roles[k] != "proofread": M[f"{i}/{roles[k]}"] = z["L"][:, k]
    acc.update({k: float((m == truth).mean()) for k, m in M.items() if k not in acc}); pc.update({k: piece(m.reshape(512, 768)) for k, m in M.items() if k not in pc})
    for r in e["rows"]:
        if r["config"] not in ("all8", "rand3", "given3", "g2o1"): continue
        ids = r["ids"]; n = len(ids)
        ag = np.array([np.mean([(M[a] == M[b]).mean() for b in ids if b != a]) for a in ids]); q = np.array([acc[k] for k in ids])
        br = np.array([pc[k] > .001 for k in ids]); ag1 = np.where(br & ~br.all(), -1, ag)
        rows.append(dict(seq=SEQ[i], config=r["config"], best=q.max(), agree=q[ag.argmax()], agree_piece=q[ag1.argmax()], judge=acc[r["top"]], rand=q.mean()))
R = pd.DataFrame(rows); out = ["# E34: lamella pools of our own models' masks: share of pixels lost by the first mask against the best (half size)", "",
                               "| pool | draws | agreement | one piece, then agreement | shipped judge (image fit after one piece) | random |", "|---|---|---|---|---|---|"]
for cfg, g in R.groupby("config"):
    u = g.groupby("seq").mean(numeric_only=True); f = lambda c: f"{(u.best - u[c]).mean() * 100:.2f}%"
    rng = np.random.default_rng(0); d = (u.agree_piece - u.judge); bs = [d.iloc[rng.integers(0, len(d), len(d))].mean() * 100 for _ in range(1000)]
    out.append(f"| {cfg} | {len(g)} | {f('agree')} | {f('agree_piece')} | {f('judge')} | {f('rand')} |")
    out.append(f"|  | one piece + agreement minus judge, per sequence | {d.mean() * 100:+.2f} points ({np.quantile(bs, .025):+.2f} to {np.quantile(bs, .975):+.2f}) | | | |")
txt = "\n".join(out); open(os.path.join(HERE, "report_e34.md"), "w").write(txt); print(txt)
