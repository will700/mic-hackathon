# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas"]
# ///
"""E9: can a user build the reference for NEW data from their own masks? SynapseNet (another microscope, real labels).

usage: uv run selftrain.py        -> data/_work/dayrun/e9/{case}.json  (checks: self_ref = Dice of each mask with the self-built reference)
Setting, with no label read for training: the overnight run's SynapseNet model masks on the loop volumes of half 1 come from models trained on
half 0. Their per-voxel majority is the training target ("a lab's volumes that have several masks"). The reference (overnight recipe u2d_s0) is trained on
that, then scores every model mask on the 18 sealed volumes, whose masks come from half-0 models too. So the reference never sees a label of a sealed
volume nor of half 1. Truth for scoring (evaluate.py): Dice with the real label.
"""
import json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/will/overnight/track1")); sys.path.insert(0, os.path.join(HERE, "../e1"))
NV = int(os.environ.get("NVOL", "0"))   # E9b: train on only the first NV volumes (0 = all)
OUT = os.path.join(REPO, "data/_work/dayrun/e9" if not NV else f"data/_work/dayrun/e9n{NV}")

if __name__ == "__main__":
    import torch
    import train3d as T
    from sam_checks import volume
    split = json.load(open(f"{T.T1}/split.json"))
    tr = sorted(c for c, v in split.items() if v["dataset"] == "syn" and v["part"] == "loop" and v["half"] == 1)
    te = sorted(c for c, v in split.items() if v["dataset"] == "syn" and v["part"] == "sealed")
    if NV: tr = tr[:NV]
    vols = []
    for c in tr:
        img, masks = volume(c, "synapse")
        own = [m > 0 for k, (s, m) in masks.items() if s == "track1"]
        vols.append((img, np.mean(own, 0) >= 0.5))
    print(len(tr), "training volumes (majority of", len(own), "masks each)", flush=True)
    t0 = time.time(); R = T.RECIPES["u2d_s0"]; net = T.train("syn", R, vols); print(f"trained {time.time() - t0:.0f}s", flush=True)
    os.makedirs(OUT, exist_ok=True)
    for c in te:
        img, masks = volume(c, "synapse"); ref = T.predict(net, R, "syn", np.ascontiguousarray(img)) >= 0.5
        res = {k: dict(source=s, **{("self_ref" if not NV else f"self_ref_n{NV}"): float(2 * ((m > 0) & ref).sum() / max((m > 0).sum() + ref.sum(), 1))}) for k, (s, m) in masks.items()}
        json.dump(dict(case=c, masks=res), open(f"{OUT}/{c}.json", "w")); print(c, flush=True)
