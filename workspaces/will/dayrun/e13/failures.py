# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E13: where does the reference go wrong on one given 3D mask? The 50 masks it gets most wrong, by kind of mistake and by image condition.

usage: uv run failures.py      -> e13/report_e13.md
Most wrong = largest gap between the mask's rank by the reference (e3sub_ens1_dice) and its rank by true quality (vote), pooled per dataset.
Kind = main kind of the mask's true mistake (E10). Image condition = the overnight image measures of the volume (workspaces/will/overnight/design/cases.csv.gz).
Also: does the reference's order inside a volume depend on image condition? (Spearman over volumes)
"""
import glob, json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402
KINDS = ["missed objects", "extra objects", "too thick", "too thin"]
Q = E.truth_table(); X = E.load_checks()
C = pd.read_csv(f"{E.REPO}/workspaces/will/overnight/design/cases.csv.gz").set_index("case")
IM = [c for c in C.columns if c.startswith("img_")]
kind = {}
for f in glob.glob(f"{E.DW}/e10/*.json"):
    for k, v in json.load(open(f))["masks"].items(): kind[k] = KINDS[int(np.argmax(v["truth"]))]
out = ["# E13: where the reference goes wrong (given 3D masks, one at a time, truth = vote)", ""]
for ds in ["vesicle", "placenta"]:
    D = Q[(Q.dataset == ds) & (Q.source == "given") & Q.part.isin(["loop", "sealed"])].merge(X[["e3sub_ens1_dice"]], left_on="mask_id", right_index=True)
    D["kind"] = D.mask_id.map(kind); D["gap"] = D.e3sub_ens1_dice.rank(pct=True) - D.quality.rank(pct=True)
    W = D.reindex(D.gap.abs().sort_values(ascending=False).index).head(50)
    out += [f"## {ds}", "", f"- all masks by true kind: {D.kind.value_counts().to_dict()}",
            f"- 50 most wrong: scored too high {int((W.gap > 0).sum())}, too low {int((W.gap < 0).sum())}; by kind: {W.kind.value_counts().to_dict()}",
            f"- scored too high (bad masks it trusts), by kind: {W[W.gap > 0].kind.value_counts().to_dict()}",
            f"- volumes among the 50: {W.case.value_counts().head(6).to_dict()}"]
    per = D.groupby("case").apply(lambda d: d.e3sub_ens1_dice.rank().corr(d.quality.rank()), include_groups=False)
    V = C.reindex(per.index)[IM].assign(order=per)
    cors = {c: round(V[c].rank().corr(V.order.rank()), 2) for c in IM}
    out += [f"- order inside a volume against image condition (Spearman over {len(V)} volumes): {cors}",
            f"- mean gap by kind (positive = the reference is too kind to that kind of mistake): {D.groupby('kind').gap.mean().round(2).to_dict()}", ""]
txt = "\n".join(out); open(os.path.join(HERE, "report_e13.md"), "w").write(txt); print(txt)
