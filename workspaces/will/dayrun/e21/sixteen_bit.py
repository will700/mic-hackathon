# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E21: the corrected lamella mask first among the 4 given, on 16-bit images (image fit: 32%) against 8-bit.
Giorgia's open question (AGENTS.md, 16 Dec): what do we do with 16-bit lamella images? Do any day-run checks (our fold models,
SAM2, micro-sam, features, edges) work there? Every check fixed before looking; orientation as stored (higher = better).
Choice inside the 16-bit set is left-one-sequence-out (6 sequences), so the 'best on 16-bit' number is not picked on its own test.
usage (repo root): uv run workspaces/will/dayrun/e21/sixteen_bit.py
"""
import json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402

sp = json.load(open(f"{E.REPO}/shared/splits/lamella_split.json"))
CL = {i: c["cluster_id"] for c in sp["clusters"] for i in c["ids"]}
BITS = {i: int(str(c["bits"]).strip("uint")) for c in sp["clusters"] for i in c["ids"]}
Q = E.truth_table(); X = E.load_checks()
D = Q[(Q.dataset == "lamella") & (Q.source != "track1")].merge(X, left_on="mask_id", right_index=True, how="left")
# sweep signals (saved in a shuffled slot order; same shuffle as workspaces/yoel/given-masks/call_questions.py)
S = json.load(open(f"{E.REPO}/workspaces/will/sweep-lamella/scores.json"))
key = {r["image_id"]: r for r in pd.read_csv(f"{E.REPO}/data/fibsem/key.csv").to_dict("records")}
SRC = {"proofread": "proofread", "model_1": "model_1", "model_2": "model_2", "model_3": "model_3"}
for sig in ["energy_l1", "boundary_smooth", "edge_on_disputed_boundary", "neg_lamella_pieces"]:
    vals = {}
    for i, v in S[sig].items():
        sl = np.array(list("ABCD"))[np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)]
        for s, x in zip(sl, v): vals[f"{i}/{key[i][s]}"] = x
    D["sw_" + sig] = D.mask_id.map(vals)
D["bits"] = D.case.map(BITS); D["group"] = D.case.map(CL)
CHECKS = [c for c in D.columns if c not in Q.columns and c not in ("bits", "group") and D[c].notna().mean() > .9 and c != "cond_dark"]


def hits(d, c):
    out = {}
    for i, g in d.groupby("case"):
        v = g[c].to_numpy(float)
        if np.isnan(v).any(): continue
        t = v == v.max(); out[i] = t[g.source.to_numpy() == "proofread"].sum() / t.sum()
    return pd.Series(out)


def per_seq(h):
    return h.groupby(h.index.map(CL)).mean().mean()


def boot(h, nb=2000):
    g = h.groupby(h.index.map(CL)).mean(); rng = np.random.default_rng(0)
    b = [g.iloc[rng.integers(0, len(g), len(g))].mean() for _ in range(nb)]
    return np.quantile(b, [.025, .975])


rows = []
for c in CHECKS:
    for b in (8, 16):
        h = hits(D[D.bits == b], c)
        if len(h) < 10: continue
        lo, hi = boot(h); rows.append(dict(check=c, bits=b, images=len(h), seqs=h.index.map(CL).nunique(), per_image=h.mean(), per_seq=per_seq(h), lo=lo, hi=hi))
R = pd.DataFrame(rows)
W = R.pivot(index="check", columns="bits", values=["per_image", "per_seq"]).sort_values(("per_seq", 16), ascending=False)

# honest 'best on 16-bit': choose the check on 5 of the 6 sequences, score the 6th
d16 = D[D.bits == 16]; H = {c: hits(d16, c) for c in CHECKS}; seqs = sorted(d16.group.unique()); held = []; chosen = []
for s in seqs:
    tr = {c: per_seq(h[h.index.map(CL) != s]) for c, h in H.items()}; best = max(tr, key=tr.get); chosen.append(best)
    h = H[best]; held.append(h[h.index.map(CL) == s].mean())
lines = ["# E21: corrected lamella mask first, 16-bit against 8-bit (132 dev images; luck 25%)", "",
         f"16-bit: {d16.case.nunique()} images in {len(seqs)} sequences; 8-bit: {D[D.bits == 8].case.nunique()} images. Per sequence = each milling sequence counted once.", "",
         "| Check | 8-bit per image | 8-bit per sequence | 16-bit per image | 16-bit per sequence (95% interval) |", "|---|---|---|---|---|"]
for c, r in W.iterrows():
    q = R[(R.check == c) & (R.bits == 16)].iloc[0]
    lines.append(f"| {c} | {r[('per_image', 8)]:.0%} | {r[('per_seq', 8)]:.0%} | {r[('per_image', 16)]:.0%} | {r[('per_seq', 16)]:.0%} ({q.lo:.0%} to {q.hi:.0%}) |")
lines += ["", f"Best check chosen on 5 of the 6 16-bit sequences, scored on the 6th: {np.mean(held):.0%} per sequence (held-out values {', '.join(f'{x:.0%}' for x in held)}); chosen: {', '.join(chosen)}.",
          f"energy_l1 on the same 6 sequences: {per_seq(H['sw_energy_l1']):.0%}."]
txt = "\n".join(lines); open(os.path.join(HERE, "report_e21.md"), "w").write(txt); print(txt)
