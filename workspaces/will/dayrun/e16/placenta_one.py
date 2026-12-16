# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas"]
# ///
"""E16b: one given placenta mask: size ('bigger is better'), the reference (e3sub_ens1_dice), self-fit, or a rank average of two of them; chosen on 4 volume
folds by order inside a volume, scored on the 5th (16 loop + sealed volumes, truth = vote). usage: uv run placenta_one.py -> e16/report_e16b.md"""
import itertools, os, sys, zlib
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "../e1"))
import evaluate as E  # noqa: E402
from sam_checks import volume  # noqa: E402


def sizes(c):
    return [(k, float((m > 0).mean())) for k, (s, m) in volume(c, "placenta")[1].items() if s == "given"]


if __name__ == "__main__":
    Q = E.truth_table(); X = E.load_checks()
    D = Q[(Q.dataset == "placenta") & (Q.source == "given") & Q.part.isin(["loop", "sealed"])].merge(X[["e3sub_ens1_dice", "fit_self"]], left_on="mask_id", right_index=True)
    with Pool(8) as p: S = dict(x for r in p.map(sizes, sorted(D.case.unique())) for x in r)
    D["size"] = D.mask_id.map(S); D["fold"] = [zlib.crc32(c.encode()) % 5 for c in D.case]
    base = ["size", "e3sub_ens1_dice", "fit_self"]; C = [(b,) for b in base] + list(itertools.combinations(base, 2))
    sc = lambda d, s: d[list(s)].rank(pct=True).mean(axis=1)
    order = lambda d, v: np.nanmean([pd.Series(v[d.case == c]).rank().corr(d.quality[d.case == c].rank()) for c in d.case.unique()])
    out = ["# E16b: one given placenta mask, which check? (order inside a volume; 16 volumes; truth = vote)", "", "All candidates on all volumes (not chosen):"]
    for s in C: out.append(f"- {'+'.join(s)}: {order(D, sc(D, s)):.2f}")
    held, ch = [], []
    for f in range(5):
        tr, te = D[D.fold != f], D[D.fold == f]; best = max(C, key=lambda s: order(tr, sc(tr, s))); ch.append("+".join(best)); held.append(te.assign(v=sc(te, best)))
    H = pd.concat(held); out += ["", f"Chosen inside folds: {ch}; held-out order {order(H, H.v):.2f} (size alone {order(D, D['size']):.2f}, reference alone {order(D, D['e3sub_ens1_dice']):.2f})"]
    txt = "\n".join(out); open(os.path.join(HERE, "report_e16b.md"), "w").write(txt); print(txt)
