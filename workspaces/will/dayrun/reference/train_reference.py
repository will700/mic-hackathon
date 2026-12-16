# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch"]
# ///
"""Train the app's reference models for 3D: the overnight recipe u2d_s0 (2D U-Net, slice by slice), with saved weights.

usage: uv run train_reference.py ves|pla [RECIPE ...]       -> data/_work/dayrun/reference/{ves|pla}_{recipe}.pt
Trained on the vote of the given masks of every loop and sealed volume (never the 7 labelled volumes, never WL006/WL007), so it is the
same recipe the day run tested (E3: one such model orders one given mask as well as all 11; real labels 0.66 vesicles, 0.82 placenta).
Network, sampling, loss and training loop are imported unchanged from workspaces/will/overnight/track1/train3d.py.
"""
import json, os, sys, time
import numpy as np, torch

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/will/overnight/track1"))
import train3d as T  # noqa: E402

OUT = os.path.join(REPO, "data/_work/dayrun/reference")

if __name__ == "__main__":
    ds = sys.argv[1]; recipes = sys.argv[2:] or ["u2d_s0"]
    split = json.load(open(f"{T.T1}/split.json"))
    tr = sorted(c for c, v in split.items() if v["dataset"] == ds and v["part"] in ("loop", "sealed"))
    vols = [T.load(c) for c in tr]; os.makedirs(OUT, exist_ok=True)
    for r in recipes:
        R = T.RECIPES[r]; t0 = time.time()
        net = T.train(ds, R, vols)
        torch.save(dict(state=net.state_dict(), recipe=r, R=R, dataset=ds, trained_on=tr, seconds=time.time() - t0), f"{OUT}/{ds}_{r}.pt")
        print(ds, r, f"{len(tr)} volumes, {time.time() - t0:.0f}s", flush=True)
