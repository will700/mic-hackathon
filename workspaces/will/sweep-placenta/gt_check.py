# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "scikit-image", "scikit-learn", "tifffile", "torch", "pandas", "tabulate"]
# ///
"""FINAL CHECK ONLY (team rule of 15 Dec allows scoring against the 2 labelled volumes as a final check).

Everything (signal set, orientations, composite members) was fixed on the synthetic benchmark beforehand
(evaluate.py -> out/composite_members.json). This script is run ONCE and nothing is tuned on its output.
True Dice is computed at full 512^3 resolution; signals at 256^3 exactly as for the other 18 volumes.
"""
import json
import sys

import numpy as np
import pandas as pd
import tifffile
import torch
from scipy.stats import spearmanr

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import DATA, OUT
from evaluate import FAMILY_ORIENT, SIGNALS
from signals import image_ctx, run_group
import cnn

GT_CASES = ["WL011", "WL019"]


def ds2(a):
    return a.astype(np.float32).reshape(256, 2, 256, 2, 256, 2).mean(axis=(1, 3, 5))


def main():
    chosen = json.loads((OUT / "composite_members.json").read_text())
    rows = []
    for case in GT_CASES:
        img = ds2(tifffile.imread(DATA / "image" / f"{case}.tif"))
        gt = tifffile.imread(DATA / "sample_groundtruth" / f"{case}_gt.tif") > 0
        files = sorted((DATA / "segmentations").glob(f"{case}_pred_*.tif"))
        rng = np.random.default_rng(1000 + int(case[2:]) * 7919)
        order = rng.permutation(len(files))
        R, tdice = [], []
        for k in order:
            m = tifffile.imread(files[k]) > 0
            i = np.count_nonzero(m & gt)
            tdice.append(2 * i / (m.sum() + gt.sum()))
            R.append(ds2(m) >= 0.5)
        del gt
        R = np.stack(R)
        ctx = image_ctx(img)
        sig, _, _ = run_group(R, ctx, np.random.default_rng(int(case[2:])))
        img_t = torch.from_numpy((img - img.mean()) / img.std()).to("cuda")
        S = torch.from_numpy(R).to("cuda")
        p, _ = cnn.train_map(img_t, S, seed=int(case[2:]))
        vote = S.sum(0); disputed = (vote > 0) & (vote < len(S))
        for i in range(len(R)):
            sig[i].update(cnn.scores(S[i], p, disputed))
            rows.append({"case": case, "id": f"c{i}", "true_dice": tdice[i], **sig[i]})
        print(case, "true dice", np.round(sorted(tdice), 3).tolist(), flush=True)
    df = pd.DataFrame(rows)
    for s in SIGNALS:
        df[s] = df[s].astype(float) * FAMILY_ORIENT[s][1]
    df["composite"] = df.groupby("case")[chosen].rank(pct=True).mean(axis=1)
    df.to_csv(OUT / "gt_check_rows.csv", index=False)
    res = {}
    for s in SIGNALS + ["composite"]:
        r = {}
        for case, g in df.groupby("case"):
            r[f"rho_{case}"] = spearmanr(g[s], g.true_dice)[0] if g[s].std() > 0 else np.nan
            top = g[s].values.argmax()
            r[f"top_{case}"] = "yes" if np.isclose(g.true_dice.values[top], g.true_dice.max()) else \
                f"no (rank {int((g.true_dice > g.true_dice.values[top]).sum()) + 1})"
        res[s] = r
    T = pd.DataFrame(res).T
    T.to_csv(OUT / "gt_check.csv")
    print(T.to_markdown())


if __name__ == "__main__":
    main()
