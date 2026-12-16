# /// script
# requires-python = ">=3.10,<3.12"
# dependencies = ["cellpose<4", "numpy", "pandas", "scipy", "scikit-image", "tabulate"]
# ///
"""E30 (test queue nuclei-in-light-microscopy): the general judge (reference/judge_general.py, unchanged) on nuclei in light microscopy, nothing like our data.
Data: BBBC038v1 = Data Science Bowl 2018 stage1_train (CC0; data/outside/bbbc038/), 120 images drawn with seed 0; truth = union of the labelled nuclei.
Candidates per image (binary): thresholds otsu, li, triangle, yen, mean, isodata, local (sauvola), otsu + opening; Cellpose 3 'nuclei' and 'cyto' models.
(Cellpose's nuclei model was trained on data that includes this set, so it is a strong candidate, not a fair test of Cellpose.) Images where the median is bright
are inverted first (brightfield / H&E: dark nuclei). Spot = AUROC worst quarter (pooled); order = Spearman inside an image; 95% by redrawing images.
usage (repo root): uv run --python 3.11 workspaces/will/dayrun/e30/nuclei.py  -> e30/report_e30.md"""
import glob, os, sys
import numpy as np, pandas as pd
from skimage import io, filters, morphology, color
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "../reference")); sys.path.insert(0, os.path.join(REPO, "workspaces/will/overnight"))
from judge_general import judge_general as J  # noqa: E402
D = os.path.join(REPO, "data/outside/bbbc038/train")
ids = sorted(os.listdir(D)); ids = list(np.random.default_rng(0).choice(ids, 120, replace=False))
from cellpose import models
CP = {k: models.Cellpose(gpu=True, model_type=k) for k in ("nuclei", "cyto")}
TH = {"otsu": filters.threshold_otsu, "li": filters.threshold_li, "triangle": filters.threshold_triangle, "yen": filters.threshold_yen,
      "mean": filters.threshold_mean, "isodata": filters.threshold_isodata}
rows = []
for n, i in enumerate(ids):
    im = io.imread(f"{D}/{i}/images/{i}.png")[..., :3]; g = color.rgb2gray(im).astype(np.float32)
    if np.median(g) > .5: g = 1 - g
    gt = np.zeros(g.shape, bool)
    for f in glob.glob(f"{D}/{i}/masks/*.png"): gt |= io.imread(f) > 0
    C = {k: g > f(g) for k, f in TH.items()}
    C["local"] = g > filters.threshold_sauvola(g, window_size=51); C["otsu_open"] = morphology.binary_opening(C["otsu"], morphology.disk(2))
    for k, m in CP.items(): C["cellpose_" + k] = m.eval(g, diameter=None, channels=[0, 0])[0] > 0
    names = list(C); ms = [C[k].astype(np.uint8) for k in names]
    dice = [float(2 * (C[k] & gt).sum() / max(C[k].sum() + gt.sum(), 1)) for k in names]
    one = [J(g, [m])["masks"][0]["rank_score"] for m in ms]; allm = [r["rank_score"] for r in J(g, ms)["masks"]]
    for k, d, a, b in zip(names, dice, one, allm): rows.append(dict(image=i, cand=k, dice=d, one=a, all=b))
    if n % 20 == 0: print(n, flush=True)
R = pd.DataFrame(rows); bad = (R.dice < R.dice.quantile(.25)).values; u = R.image.unique(); ix = {k: np.flatnonzero(R.image.values == k) for k in u}
rng = np.random.default_rng(0); B = [np.concatenate([ix[k] for k in rng.choice(u, len(u))]) for _ in range(1000)]


def auroc(s, b):
    s, b = np.asarray(s, float), np.asarray(b, bool); n1, n0 = b.sum(), (~b).sum(); r = pd.Series(-s).rank().values
    return (r[b].sum() - n1 * (n1 + 1) / 2) / (n1 * n0) if n1 and n0 else np.nan


out = [f"# E30: the general judge on nuclei (BBBC038 / DSB 2018, {len(u)} images, {R.cand.nunique()} candidates each; truth = labelled nuclei)", "",
       "| judge | spot (worst quarter) | order inside an image | picks a mask within 0.02 Dice of the best |", "|---|---|---|---|"]
for col, name in (("one", "1 mask (loose pieces + borders on edges)"), ("all", f"all {R.cand.nunique()} masks (agreement)")):
    bs = [auroc(R[col].values[b], bad[b]) for b in B]; o = R.groupby("image").apply(lambda d: d[col].rank().corr(d.dice.rank()), include_groups=False)
    pk = R.groupby("image").apply(lambda d: d.dice.max() - d.dice.iloc[int(np.argmax(d[col].values))] <= .02, include_groups=False)
    ob = [o.sample(len(o), replace=True, random_state=k).mean() for k in range(1000)]
    out.append(f"| {name} | {auroc(R[col], bad):.2f} ({np.nanquantile(bs, .025):.2f} to {np.nanquantile(bs, .975):.2f}) | {o.mean():.2f} ({np.quantile(ob, .025):.2f} to {np.quantile(ob, .975):.2f}) | {pk.mean():.0%} |")
out += ["", "Candidates, mean Dice with the truth: " + ", ".join(f"{k} {v:.2f}" for k, v in R.groupby("cand").dice.mean().sort_values(ascending=False).items()),
        f"Worst-quarter line: Dice below {R.dice.quantile(.25):.2f}."]
txt = "\n".join(out); open(os.path.join(HERE, "report_e30.md"), "w").write(txt); print(txt)
