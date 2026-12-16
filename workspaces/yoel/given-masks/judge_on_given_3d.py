# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "pandas", "tifffile", "imagecodecs", "scikit-learn", "scikit-image"]
# ///
"""Our real job: grade the masks we were GIVEN. Runs Will's overnight judge, unchanged, on the 5 vesicle and 2 placenta volumes that have a true answer.
Once with all given masks together (8 or 10), once with each mask alone. One run, nothing tuned. Dice against the true answer only scores the result.
Run from the repo root: uv run workspaces/yoel/given-masks/judge_on_given_3d.py"""
import sys, time
from pathlib import Path
import numpy as np, pandas as pd, tifffile
from scipy.stats import spearmanr
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "workspaces/will/overnight/judge"))
from overnight_judge import overnight_judge as judge, PARAMS
SETS = {"vesicle": (R / "data/cryoet/CryoET_Synaptic_Vesicle", ["CryoET008", "CryoET020", "CryoET024", "CryoET030", "CryoET042"]),
        "placenta": (R / "data/placenta/Hackathon", ["WL011", "WL019"])}
one = lambda d, name: tifffile.imread(next(p for e in ("tif", "tiff") for p in d.glob(f"{name}.{e}")))
dice = lambda a, b: 2 * (a & b).sum() / (a.sum() + b.sum())

if __name__ == "__main__":
    print("judge", PARAMS["version"]); rows = []
    for obj, (d, cases) in SETS.items():
        for n, c in enumerate(cases):
            t0 = time.time(); img = one(d / "image", c); gt = one(d / "sample_groundtruth", c + "_gt") > 0
            files = sorted((d / "segmentations").glob(f"{c}_pred_*")); files = [files[i] for i in np.random.default_rng(n).permutation(len(files))]
            ms = [(tifffile.imread(f) > 0).astype(np.uint8) for f in files]; assert all(m.shape == gt.shape == img.shape for m in ms), (c, img.shape, gt.shape)
            q = np.array([dice(m > 0, gt) for m in ms]); B = np.array([m[::2, ::2, ::2] > 0 for m in ms])
            med = [np.median([dice(a, b) for j, b in enumerate(B) if j != i]) for i, a in enumerate(B)]      # plain agreement, as in the 15 Dec sweeps
            out = judge(img, ms, obj); alone = [judge(img, [m], obj) for m in ms]
            for i, f in enumerate(files):
                rows.append(dict(object=obj, case=c, mask=f.stem, dice=q[i], together=out["masks"][i]["rank_score"], quality=out["masks"][i]["quality"], median_dice=med[i],
                                 alone=alone[i]["masks"][0]["rank_score"], verdict_together=out["verdict"]["balanced"], verdict_alone=alone[i]["verdict"]["balanced"]))
            print(f"{c}: {len(ms)} masks, {time.time() - t0:.0f} s", flush=True)
    T = pd.DataFrame(rows); T.to_csv(Path(__file__).with_name("judge_on_given_3d.csv"), index=False)
    print(f"\n{'':10s} {'':26s} rank correlation with true quality | true Dice of its pick (best, average)")
    for c, g in T.groupby("case"):
        for k in ("together", "median_dice", "alone"):
            p = g.dice[g[k] == g[k].max()].mean()
            print(f"{c:10s} {dict(together='judge, all masks', median_dice='plain agreement', alone='judge, one mask at a time')[k]:26s} {spearmanr(g[k], g.dice).statistic:+.2f} | {p:.3f} ({g.dice.max():.3f}, {g.dice.mean():.3f})")
        print(f"{c:10s} verdict with all masks: {g.verdict_together.iloc[0]}; alone: {g.verdict_alone.value_counts().to_dict()}")
