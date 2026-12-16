# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs", "scikit-image", "scikit-learn", "onnxruntime"]
# ///
"""E40 (expert review P0): placenta volumes with byte-identical given masks. Run the shipped judge with each exact copy kept once (copies then share
their original's score) against the order as shipped (E26 cache). Truth: real labels (WL011, WL019, looked at again) and the leave-one-out vote elsewhere.
usage (repo root): uv run workspaces/will/dayrun/e40/copies.py -> e40/report_e40.md"""
import glob, hashlib, json, os, sys
import numpy as np, tifffile
from scipy.stats import spearmanr
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "../reference"))
import evaluate as E  # noqa: E402
from judge_with_reference import judge_with_reference_accept as J  # noqa: E402
D = f"{E.REPO}/data/placenta/Hackathon"; LOO = E.loo_quality(); out = ["# E40: placenta with exact copies kept once (the shipped judge, all given masks)", "", "| volume | copies | order now | copies once | first now (truth) | first, copies once (truth) |", "|---|---|---|---|---|---|"]
for f in sorted(glob.glob(f"{E.DW}/e26/WL*.json")):
    d = json.load(open(f)); files = d["files"]; c = d["case"]
    h = [hashlib.md5(open(f"{D}/segmentations/{x}", "rb").read()).hexdigest() for x in files]
    if len(set(h)) == len(h): continue
    keep = [i for i, x in enumerate(h) if h.index(x) == i]
    img = tifffile.imread(f"{D}/image/{c}.tif"); ms = [tifffile.imread(f"{D}/segmentations/{files[i]}") > 0 for i in keep]
    r = J(img, ms, "placenta"); sk = [x["rank_score"] for x in r["masks"]]; s1 = np.array([sk[keep.index(h.index(x))] for x in h])
    ids = [f"{c}/given_{x.split('_pred_')[1][:-4]}" for x in files]
    truth = np.array(d["real"]) if d["real"] else np.array([LOO[k] for k in ids]); s0 = np.array(d["scores"])
    out.append(f"| {c} ({'real label' if d['real'] else 'vote'}) | {len(h) - len(keep)} | {spearmanr(s0, truth)[0]:.3f} | {spearmanr(s1, truth)[0]:.3f} | {truth[np.argmax(s0)]:.3f} | {truth[np.argmax(s1)]:.3f} (best {truth.max():.3f}) |")
    print(out[-1], flush=True)
txt = "\n".join(out); open(os.path.join(HERE, "report_e40.md"), "w").write(txt); print(txt)
