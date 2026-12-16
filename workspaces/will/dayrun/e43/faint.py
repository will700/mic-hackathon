# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-image", "scikit-learn", "tifffile", "imagecodecs", "onnxruntime", "torch"]
# ///
"""E43 (test queue, Fred): does Fred's faint-border weighting ('all by seen', workspaces/fred/failures/lines/weights_test.py) improve judge v6's lamella
order with the 4 given masks? Weight per pixel (same for all masks, no answer): where any masks differ (dilated 2 px), the local edge strength
(max-filtered gradient, 5 px) over a clear border's (90th percentile where all masks agree on a border), at most 1; elsewhere 1. It multiplies both
the image-fit term and the border term of v6's energy (_energy_v6, replaced inside this script only; v6 imported unchanged otherwise).
Measured: the corrected mask first among the 4 given, on Fred's look half (workspaces/fred/failures/split.csv; 65 images, 21 sequences) per image and per
sequence, 8-bit and 16-bit; the check half only if look shows a clear gain (argument 'check').
usage (repo root): uv run workspaces/will/dayrun/e43/faint.py look|check -> e43/report_e43_<half>.md"""
import csv, json, os, sys
import numpy as np, pandas as pd
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/yoel/judge-audit"))
import judge_v6 as V  # noqa: E402
ORIG = V._energy_v6
SP = json.load(open(f"{REPO}/shared/splits/lamella_split.json")); SEQ = {i: c["cluster_id"] for c in SP["clusters"] for i in c["ids"]}
BITS = {i: int(str(c["bits"]).strip("uint")) for c in SP["clusters"] for i in c["ids"]}
HALF = {r["sequence"]: r["half"] for r in csv.DictReader(open(f"{REPO}/workspaces/fred/failures/split.csv"))}


def edges(m):
    b = np.zeros(m.shape, bool); v = m[1:] != m[:-1]; h = m[:, 1:] != m[:, :-1]; b[1:] |= v; b[:-1] |= v; b[:, 1:] |= h; b[:, :-1] |= h; return b


def weighted(img_iqr, ms, erode_r=3):
    e, probs, disp, stray = ORIG(img_iqr, ms, erode_r)
    if probs is None: return e, probs, disp, stray
    L = np.stack(ms); differ = (L != L[0]).any(0); g = ndi.gaussian_gradient_magnitude(img_iqr, 1.5); E = [edges(m) for m in ms]
    sure = np.all(E, axis=0); ref = np.percentile(g[sure], 90) if sure.sum() > 50 else np.percentile(g, 99)
    w = np.where(ndi.binary_dilation(differ, iterations=2), np.clip(ndi.maximum_filter(g, 5) / ref, 0, 1), 1.0)
    lp = np.log(np.clip(probs, 1e-22, 1.0)); Ld = np.stack([m.ravel() for m in ms], 1)[disp.ravel()]; wd = w.ravel()[disp.ravel()]; idx = np.arange(len(Ld))
    return np.array([float((lp[idx, Ld[:, a]] * wd).sum() - (w * E[a]).sum()) for a in range(len(ms))]), probs, disp, stray


def one(i):
    D = "data/fibsem/"; row = {r["image_id"]: r for r in csv.DictReader(open(f"{REPO}/{D}data.csv"))}[i]; key = {r["image_id"]: r for r in csv.DictReader(open(f"{REPO}/{D}key.csv"))}[i]
    import tifffile
    img = tifffile.imread(f"{REPO}/{D}{row['image']}"); names = [key[s] for s in "ABCD"]; ms = [tifffile.imread(f"{REPO}/{D}{row['label_' + s]}") for s in "ABCD"]
    out = dict(image=i, seq=SEQ[i], bits=BITS[i])
    for name, fn in (("v6", ORIG), ("v6 + faint borders", weighted)):
        V._energy_v6 = fn; r = V._several_lamella(img, ms); s = np.array([x["rank_score"] for x in r["masks"]]); t = s == s.max()
        out[name] = float(t[names.index("proofread")] / t.sum())
    V._energy_v6 = ORIG; return out


if __name__ == "__main__":
    half = sys.argv[1]; ids = [i for i in sorted(SP["dev"]) if HALF.get(SEQ[i]) == half]
    from multiprocessing import Pool
    with Pool(10) as p: R = pd.DataFrame(p.map(one, ids))
    out = [f"# E43: Fred's faint-border weighting in judge v6, corrected mask first among the 4 given ({half} half: {len(R)} images, {R.seq.nunique()} sequences; luck 25%)", "",
           "| images | rule | per image | per sequence |", "|---|---|---|---|"]
    for lab, g in (("all", R), ("8-bit", R[R.bits == 8]), ("16-bit", R[R.bits == 16])):
        for c in ("v6", "v6 + faint borders"):
            out.append(f"| {lab} ({len(g)}) | {c} | {g[c].mean():.1%} | {g.groupby('seq')[c].mean().mean():.1%} |")
    d = (R["v6 + faint borders"] - R["v6"]); out += ["", f"Images fixed {int((d > 0).sum())}, broken {int((d < 0).sum())} (sequences fixed: {sorted(R.seq[d > 0].unique())}; broken: {sorted(R.seq[d < 0].unique())})."]
    txt = "\n".join(out); open(os.path.join(HERE, f"report_e43_{half}.md"), "w").write(txt); print(txt)
