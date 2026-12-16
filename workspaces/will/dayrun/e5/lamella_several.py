# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas"]
# ///
"""Lamella, the 3 given model masks: spot the worst quarter with agreement alone (mean pixel agreement with the other two; Yoel's check: 0.93), or with our
fold-model reference as a fourth 'other mask' (mean over the other two and the reference's majority label). 132 dev images, sequences redrawn for intervals.

usage: uv run lamella_several.py     -> e5/report_lamella_several.md
"""
import json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../e1")); sys.path.insert(0, os.path.join(HERE, ".."))
from sam_checks import lamella, REPO  # noqa: E402
SP = json.load(open(f"{REPO}/shared/splits/lamella_split.json")); DEV = sorted(SP["dev"]); CL = {i: c["cluster_id"] for c in SP["clusters"] for i in c["ids"]}
G = ("model_1", "model_2", "model_3")


def run(i):
    img, masks = lamella(i); M = {s: m[0] for k, (s, m) in masks.items()}
    own = np.stack([m[0] for k, (s, m) in masks.items() if s == "track1"]); ref = np.stack([(own == v).sum(0) for v in range(5)]).argmax(0)
    rows = []
    for s in G:
        a = [(M[s] == M[o]).mean() for o in G if o != s]; r = (M[s] == ref).mean()
        rows.append(dict(image=i, seq=CL[i], source=s, q=(M[s] == M["proofread"]).mean(), agree=np.mean(a), ref=r, agree_ref=np.mean(a + [r])))
    return rows


if __name__ == "__main__":
    import evaluate as E
    with Pool(16) as p: D = pd.DataFrame([r for rs in p.map(run, DEV) for r in rs])
    bad = (D.q < D.q.quantile(.25)).to_numpy(); B = E.boot_groups(D.seq.to_numpy(), nb=2000)
    out = ["# Lamella, 3 given model masks: agreement alone or with our reference as a 4th mask (spot the worst quarter; 396 masks, 42 sequences)", ""]
    res = {c: E.auroc(D[c].to_numpy(), bad) for c in ("agree", "ref", "agree_ref")}
    bs = {c: np.array([E.auroc(D[c].to_numpy()[b], bad[b]) for b in B]) for c in res}
    for c in res: out.append(f"- {c}: {res[c]:.2f} ({np.nanquantile(bs[c], .025):.2f} to {np.nanquantile(bs[c], .975):.2f})")
    d = bs["agree_ref"] - bs["agree"]; out.append(f"- agree_ref minus agree: {res['agree_ref'] - res['agree']:+.3f} ({np.nanquantile(d, .025):+.3f} to {np.nanquantile(d, .975):+.3f})")
    txt = "\n".join(out); open(os.path.join(HERE, "report_lamella_several.md"), "w").write(txt); print(txt)
