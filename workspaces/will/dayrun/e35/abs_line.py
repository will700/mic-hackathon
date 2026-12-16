# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas"]
# ///
"""E35: a lamella Accept promise on an absolute line. From the E23b cache (the shipped judge, full size): score = the first mask's calibrated quality.
Bad = the first mask below L of pixels right, L in {0.99, 0.995}. Cut chosen on the 3 given model masks (given3) in 5 folds of milling sequences: the lowest
score whose accepted given draws are at most t bad (t = 5%, 10%); applied to the held-out fold's given3 and to every pool of our models' masks.
usage (repo root): uv run workspaces/will/dayrun/e35/abs_line.py -> e35/report_e35.md"""
import glob, json, os
import numpy as np, pandas as pd
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../..")); HERE = os.path.dirname(os.path.abspath(__file__))
SP = json.load(open(f"{REPO}/shared/splits/lamella_split.json")); SEQ = {i: c["cluster_id"] for c in SP["clusters"] for i in c["ids"]}
R = []
for f in glob.glob(f"{REPO}/data/_work/dayrun/e23b/*.json"):
    d = json.load(open(f))
    for r in d["rows"]:
        if len(r["ids"]) < 3: continue
        R.append(dict(seq=SEQ[d["image"]], config=r["config"], s=r["quality"][r["ids"].index(r["top"])], acc=r["acc_top"]))
R = pd.DataFrame(R); seqs = np.array(sorted(R.seq.unique())); fold = dict(zip(seqs, np.random.default_rng(0).permutation(len(seqs)) % 5)); R["fold"] = R.seq.map(fold)
out = ["# E35: lamella Accept promise on an absolute line (cut set on the 3 given model masks in sequence folds; applied to pools of our models' masks)", "",
       "| line | target | pool | accepted | bad among accepted (per sequence) |", "|---|---|---|---|---|"]
for L in (0.99, 0.995):
    R["bad"] = R.acc < L
    for t in (.05, .10):
        acc = np.zeros(len(R), bool)
        for f in range(5):
            tr = R[(R.fold != f) & (R.config == "given3")]; cut = np.inf
            for v in np.sort(tr.s.unique()):
                a = tr[tr.s >= v]
                if len(a) >= 5 and a.bad.mean() <= t: cut = v; break
            te = (R.fold == f).values; acc[te] = R.s.values[te] >= cut
        R["acc_"] = acc
        for cfg in ("given3", "g2o1", "rand3", "seeds3", "all8"):
            g = R[R.config == cfg]; a = g[g.acc_]
            bad = a.groupby("seq").bad.mean().mean() if len(a) else float("nan")
            out.append(f"| {L:.1%} | {t:.0%} | {cfg} | {g.acc_.mean():.0%} | {bad:.1%} ({a.seq.nunique()} seq); base rate {g.bad.mean():.0%} |")
txt = "\n".join(out); open(os.path.join(HERE, "report_e35.md"), "w").write(txt); print(txt)
