# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas"]
# ///
"""E16 (from the leak audit): is the reference more than mask size? Size = foreground share of the given mask ('bigger is better', and its reverse).
Order inside a volume against true quality: labelled volumes (real labels, full size, reference = deployed model scores in reference/validate.csv) and
loop + sealed volumes (truth = vote, reference = e3sub_ens1_dice). usage: uv run size_baseline.py -> e16/report_e16.md"""
import glob, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd, tifffile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "../e1"))
import evaluate as E  # noqa: E402
from sam_checks import volume  # noqa: E402


def sizes(args):
    ds, c = args; _, M = volume(c, ds); return [(k, float((m > 0).mean())) for k, (s, m) in M.items() if s == "given"]


if __name__ == "__main__":
    Q = E.truth_table(); X = E.load_checks()
    G = Q[(Q.source == "given") & Q.dataset.isin(["vesicle", "placenta"]) & Q.part.isin(["loop", "sealed"])]
    with Pool(12) as p: S = dict(x for r in p.map(sizes, sorted(set(zip(G.dataset, G.case)))) for x in r)
    G = G.assign(size=G.mask_id.map(S)).merge(X[["e3sub_ens1_dice"]], left_on="mask_id", right_index=True)
    V = pd.read_csv(os.path.join(HERE, "../reference/validate.csv"))
    D0 = {"vesicle": "data/cryoet/CryoET_Synaptic_Vesicle", "placenta": "data/placenta/Hackathon"}
    V["size"] = [float((tifffile.imread(f"{E.REPO}/{D0[o]}/segmentations/{m}") > 0).mean()) for o, m in zip(V.object, V["mask"])]
    sp = lambda d, a, b: d[a].rank().corr(d[b].rank())
    out = ["# E16: is the reference more than mask size? (order inside a volume, Spearman)", "", "## Labelled volumes, real labels, deployed reference", "",
           "| volume | size | reference |", "|---|---|---|"]
    for (o, c), d in V.groupby(["object", "case"]): out.append(f"| {c} | {sp(d, 'size', 'true_dice'):+.2f} | {sp(d, 'ref_agree', 'true_dice'):+.2f} |")
    out += ["", "## Loop and sealed volumes, truth = vote, half-trained reference (mean over volumes, 95%)", "", "| object | size | reference | reference minus size |", "|---|---|---|---|"]
    for ds, g in G.groupby("dataset"):
        per = g.groupby("case").apply(lambda d: (sp(d, "size", "quality"), sp(d, "e3sub_ens1_dice", "quality")), include_groups=False)
        a = np.array([x[0] for x in per]); b = np.array([x[1] for x in per]); rng = np.random.default_rng(0)
        bs = [np.nanmean((b - a)[rng.integers(0, len(a), len(a))]) for _ in range(1000)]
        out.append(f"| {ds} ({len(a)}) | {np.nanmean(a):+.2f} | {np.nanmean(b):+.2f} | {np.nanmean(b - a):+.2f} ({np.nanquantile(bs, .025):+.2f} to {np.nanquantile(bs, .975):+.2f}) |")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e16.md"), "w").write(txt); print(txt)
