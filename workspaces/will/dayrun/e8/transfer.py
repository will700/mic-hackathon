# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas"]
# ///
"""E8: does the vesicle reference (trained on the challenge's cryo-ET vesicle volumes) carry over to another microscope (SynapseNet, real labels)?

usage: uv run transfer.py        -> data/_work/dayrun/e8/{case}.json, then prints the spot / order of ref_agree on our SynapseNet model masks
The deployed reference (reference/reference_check.py, object='vesicle') is run unchanged on each SynapseNet tomogram (t1 cache image) and scores our
8 SynapseNet model masks. Its own Dice with the real label is saved too (how good the reference itself is there).
"""
import json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "../reference")); sys.path.insert(0, os.path.join(HERE, "../e1")); sys.path.insert(0, os.path.join(HERE, ".."))
from reference_check import ref_agree  # noqa: E402
from sam_checks import volume, cases, W  # noqa: E402

OUT = os.path.join(REPO, "data/_work/dayrun/e8")
os.makedirs(OUT, exist_ok=True)
for c in cases("synapse"):
    f = f"{OUT}/{c}.json"
    if os.path.exists(f): continue
    img, masks = volume(c, "synapse"); z = np.load(f"{W}/t1/cache/{c}.npz"); sh = tuple(z["shape"])
    lab = np.unpackbits(z["vote"], axis=-1)[..., : sh[-1]] > 0; ctx = {}
    res = {k: dict(source=s, ref_agree=ref_agree(img, m, ctx, object="vesicle")["value"]) for k, (s, m) in masks.items()}
    ref = ctx["ref_vesicle"]; d = 2 * (ref & lab).sum() / max(ref.sum() + lab.sum(), 1)
    json.dump(dict(case=c, ref_vs_label=float(d), masks=res), open(f, "w")); print(c, f"reference vs label {d:.3f}", flush=True)
