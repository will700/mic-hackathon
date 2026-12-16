# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas"]
# ///
"""The lab's case: only the 3 given model masks, no corrected mask in the pool. Which mask does each rule put first, and how many pixels does that
lose against the truly best of the three (truth = the corrected mask)? The network is the 'set' picker of learned_pick.py, trained with the corrected
mask in the pool (other sequences), scored here on pools without it. Per image and per milling sequence.
usage (repo root): uv run workspaces/will/judge100/lab_case.py   (needs pick_set_s6.csv and v6_lamella.csv in data/_work/judge100/)"""
import glob, os
import numpy as np, pandas as pd

W = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")), "data/_work/judge100"); M = ["model_1", "model_2", "model_3"]
df = pd.concat([pd.read_csv(f) for f in glob.glob(f"{W}/pick_set_s*.csv") if "three_model_1" in open(f).readline()])
g = df.groupby("image_id")[["three_" + m for m in M]].mean(); seq = df.drop_duplicates("image_id").set_index("image_id").sequence.loc[g.index].values
v = pd.read_csv(f"{W}/v6_lamella.csv").set_index("image_id").loc[g.index]; R = v[["right_" + m for m in M]].values; n = len(g); rng = np.random.default_rng(0)
print(f"{n} dev images, {len(set(seq))} sequences, {df.seed.nunique()} networks averaged; the best of the 3 model masks has {100 * (1 - R.max(1)).mean():.3f}% of pixels wrong on average")


def row(name, lost):
    s = pd.Series(lost).groupby(seq).mean().values; b = [s[rng.integers(0, len(s), len(s))].mean() for _ in range(5000)]
    print(f"{name:32s} truly best in {100 * np.mean(lost == 0):3.0f}%   pixels lost {100 * lost.mean():.3f}% per image, {100 * s.mean():.3f}% per sequence ({100 * np.percentile(b, 2.5):.3f} to {100 * np.percentile(b, 97.5):.3f})")
    return s


picks = {"network (trained to find the corrected mask)": np.argmax(g.values, 1), "judge v6": np.argmax(v[["v6three_" + m for m in M]].values, 1),
         "plain agreement": np.argmax(v[["agree_" + m for m in M]].values, 1)}
per = {k: row(k, R.max(1) - R[np.arange(n), p]) for k, p in picks.items()}; row("a random pick (expected)", (R.max(1)[:, None] - R).mean(1))
d = per["network (trained to find the corrected mask)"] - per["judge v6"]; b = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(5000)]
print(f"network minus judge v6, per sequence: {100 * d.mean():+.3f} points of pixels ({100 * np.percentile(b, 2.5):+.3f} to {100 * np.percentile(b, 97.5):+.3f}); below 0 = the network loses fewer")
print("first place goes to:", {k: dict(zip(M, np.bincount(p, minlength=3).tolist())) for k, p in picks.items()})
