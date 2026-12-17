# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-image", "tabulate"]
# ///
"""Quick cross-dataset check for the team sticky:
  "One mask of another object: score loose pieces only (0.756 -> 0.846 on lamella)?"

Compares 5 scoring rules for 1-mask `--object other` across ALL available datasets
(SynapseNet 55 vols, MitoEM 21 vols, BBBC038 cell nuclei 120 imgs, Lamella own & given, Vesicles own, Placenta own):
  1. `loose_only`    : s_frag = exp(shape_frag)
  2. `v6_edge_only`  : s_edge = fit_edge / (1 + max(fit_edge, 0))
  3. `v5_other`      : 0.5 * s_frag + 0.5 * clip(fit_edge, 0, 1)
  4. `v6_other`      : 0.5 * s_frag + 0.5 * s_edge  (current Judge v6)
  5. `loose_85_15`   : 0.85 * s_frag + 0.15 * s_edge (loose-dominant, keeps image awareness)

Reports BOTH:
  - `spot`  = AUROC for the worst quarter of masks across images/volumes (queue priority)
  - `order` = mean Spearman rank correlation within each image/volume (2-mask / multi-candidate ordering)
"""
from __future__ import annotations

import glob
import json
import os
import pathlib
import sys

import numpy as np
import pandas as pd
from skimage import color, filters, io, morphology

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
OV = REPO / "workspaces/will/overnight"
sys.path.insert(0, str(REPO / "shared/app"))
from mask_inbox.judge.v6 import checks as T  # noqa: E402

SP = json.load(open(REPO / "shared/splits/lamella_split.json"))
SEQ = {i: c["cluster_id"] for c in SP["clusters"] for i in c["ids"]}


def auroc(s, bad):
    s, bad = np.asarray(s, float), np.asarray(bad, bool)
    n1, n0 = bad.sum(), (~bad).sum()
    if not n1 or not n0:
        return np.nan
    r = pd.Series(-s).rank().values
    return float((r[bad].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def order_spearman(d, col):
    return d.groupby("case").apply(
        lambda g: g[col].rank().corr(g.q.rank()) if g[col].nunique() > 1 and g.q.nunique() > 1 else np.nan,
        include_groups=False,
    )


def score_variants(df: pd.DataFrame) -> pd.DataFrame:
    sf = np.exp(df["shape_frag"].values.astype(float))
    fe = df["fit_edge"].values.astype(float)
    se_v5 = np.clip(fe, 0.0, 1.0)
    se_v6 = fe / (1.0 + np.maximum(fe, 0.0))
    return df.assign(
        loose_only=sf,
        v6_edge_only=se_v6,
        v5_other=0.5 * sf + 0.5 * se_v5,
        v6_other=0.5 * sf + 0.5 * se_v6,
        loose_85_15=0.85 * sf + 0.15 * se_v6,
    )


def eval_table(name: str, d: pd.DataFrame, is_lamella: bool = False) -> list[dict]:
    d = score_variants(d.dropna(subset=["shape_frag", "fit_edge", "q"]))
    bad = (d.q < d.q.quantile(0.25)).values
    out = []
    for col in ("loose_only", "v6_edge_only", "v5_other", "v6_other", "loose_85_15"):
        sp = auroc(d[col], bad)
        o = order_spearman(d, col)
        if is_lamella:
            o = o.groupby(o.index.map(SEQ)).mean()
        out.append({"dataset": name, "rule": col, "spot": sp, "order": float(o.dropna().mean())})
    return out


def eval_nuclei() -> pd.DataFrame | None:
    d_root = REPO / "data/outside/bbbc038/train"
    if not d_root.exists():
        return None
    ids = sorted(os.listdir(d_root))
    ids = list(np.random.default_rng(0).choice(ids, min(120, len(ids)), replace=False))
    TH = {
        "otsu": filters.threshold_otsu, "li": filters.threshold_li,
        "triangle": filters.threshold_triangle, "yen": filters.threshold_yen,
        "mean": filters.threshold_mean, "isodata": filters.threshold_isodata,
    }
    rows = []
    for i in ids:
        im = io.imread(f"{d_root}/{i}/images/{i}.png")[..., :3]
        g = color.rgb2gray(im).astype(np.float32)
        if np.median(g) > 0.5:
            g = 1.0 - g
        gt = np.zeros(g.shape, bool)
        for f in glob.glob(f"{d_root}/{i}/masks/*.png"):
            gt |= io.imread(f) > 0
        C = {k: g > fn(g) for k, fn in TH.items()}
        C["local"] = g > filters.threshold_sauvola(g, window_size=51)
        C["otsu_open"] = morphology.binary_opening(C["otsu"], morphology.disk(2))
        lo, hi = np.percentile(g, [1, 99])
        gn = np.clip((g - lo) / (hi - lo + 1e-9), 0.0, 1.0)
        ctx = T.features(gn, (1.0, 1.0))
        for k, m in C.items():
            mu = m.astype(np.uint8)
            dice = float(2 * (m & gt).sum() / max(m.sum() + gt.sum(), 1))
            fr = T.shape_frag(mu, ctx, frag=[1], fg=[1])["value"]
            ed = T.fit_edge(mu, ctx)["value"]
            rows.append(dict(case=i, q=dice, shape_frag=fr, fit_edge=ed))
    return pd.DataFrame(rows)


def main():
    all_rows = []
    for folder in ("design_outside", "design_mito", "design"):
        M = pd.read_csv(OV / folder / "masks.csv.gz").merge(
            pd.read_csv(OV / folder / "cases.csv.gz")[["case", "dataset", "part"]], on="case"
        )
        S = pd.read_csv(OV / folder / "scores.csv.gz").query("status == 'ok'")
        W = S[S.n_others == 0].pivot_table(index="mask_id", columns="technique", values="value").reset_index()
        for ds, Md in M.groupby("dataset"):
            d = Md.rename(columns={"true_quality": "q"}).merge(W[["mask_id", "shape_frag", "fit_edge"]], on="mask_id")
            all_rows += eval_table(f"{ds} (own/all)", d, is_lamella=(ds == "lamella"))
            if ds == "lamella":
                d_g = d[d.source.str.startswith("model_")]
                all_rows += eval_table("lamella (3 given)", d_g, is_lamella=True)

    nuc = eval_nuclei()
    if nuc is not None:
        all_rows += eval_table("nuclei BBBC038 (8 cands)", nuc, is_lamella=False)

    R = pd.DataFrame(all_rows)
    p_spot = R.pivot(index="dataset", columns="rule", values="spot")[["loose_only", "v6_edge_only", "v5_other", "v6_other", "loose_85_15"]]
    p_ord = R.pivot(index="dataset", columns="rule", values="order")[["loose_only", "v6_edge_only", "v5_other", "v6_other", "loose_85_15"]]

    lines = [
        "# Quick Check: 1-Mask `--object other` — Loose Pieces Only vs Smooth `fit_edge`",
        "",
        "## 1. Spot (AUROC for worst quarter across images/volumes — queue ordering)",
        p_spot.round(3).to_markdown(),
        "",
        "## 2. Order (Mean Spearman within an image/volume — comparing 2 masks)",
        p_ord.round(3).to_markdown(),
    ]
    txt = "\n".join(lines) + "\n"
    (HERE / "out_check_other_loose_pieces.md").write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
