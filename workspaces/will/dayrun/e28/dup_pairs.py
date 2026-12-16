# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E28 (test queue placenta-duplicate-pairs): do near-duplicate given placenta masks vouch for each other? Agreement = median Dice with the other masks;
deduplicated = masks with pairwise Dice >= T are one group; a mask's own group-mates are left out and every other group counts once (its members' mean Dice).
T in {0.95, 0.98, 0.995} fixed before looking. Order = Spearman inside a volume against the vote (18 unlabelled volumes; caveat: the vote also counts
duplicates twice) and, once, against the real label (WL011, WL019). 2x down, as the judge measures placenta.
usage (repo root): uv run workspaces/will/dayrun/e28/dup_pairs.py -> e28/report_e28.md"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "../e1"))
import evaluate as E  # noqa: E402
from sam_checks import volume, cases  # noqa: E402
Q = E.truth_table().set_index("mask_id"); TS = [0.95, 0.98, 0.995]; rows = []; groups = []
d = lambda a, b: 2 * (a & b).sum() / max(a.sum() + b.sum(), 1)
for c in cases("placenta"):
    img, M = volume(c, "placenta"); ks = [k for k, (s, m) in M.items() if s == "given"]; ms = [M[k][1] > 0 for k in ks]; n = len(ms)
    D = np.eye(n)
    for i in range(n):
        for j in range(i + 1, n): D[i, j] = D[j, i] = d(ms[i], ms[j])
    part = Q.part[ks[0]]; q = np.array([E.real_dice(c, k, "placenta") if part == "labelled" else Q.quality[k] for k in ks])
    r = dict(case=c, part=part, plain=[float(np.median([D[i, j] for j in range(n) if j != i])) for i in range(n)])
    for T in TS:
        lab = list(range(n))
        for i in range(n):
            for j in range(n):
                if D[i, j] >= T: a, b = lab[i], lab[j]; lab = [min(a, b) if x in (a, b) else x for x in lab]
        g = np.array(lab); r[f"dedup_{T}"] = [float(np.median([D[i, g == h].mean() for h in np.unique(g) if h != g[i]])) if len(np.unique(g)) > 1 else np.nan for i in range(n)]
        if T == 0.98: groups.append(f"{c}: {n} masks in {len(np.unique(g))} groups")
    r["q"] = q.tolist(); rows.append(r)
out = ["# E28: placenta agreement with near-duplicate masks counted once", ""] + ["- " + x for x in groups] + [""]
for part in ("vote (16 loop + sealed volumes)", "real label (WL011, WL019; looked at once)"):
    R = [r for r in rows if (r["part"] == "labelled") == part.startswith("real")]
    out += [f"## Order against the {part}", "", "| agreement | mean Spearman | per volume |", "|---|---|---|"]
    for col in ["plain"] + [f"dedup_{T}" for T in TS]:
        sp = [pd.Series(r[col]).rank().corr(pd.Series(r["q"]).rank()) for r in R]
        out.append(f"| {col} | {np.nanmean(sp):.3f} | {' '.join(f'{x:.2f}' for x in sp)} |")
    out.append("")
txt = "\n".join(out); open(os.path.join(HERE, "report_e28.md"), "w").write(txt); print(txt)
