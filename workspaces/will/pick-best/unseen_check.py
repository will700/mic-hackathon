# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "pandas", "tifffile", "imagecodecs", "torch"]
# ///
"""Do the two no-difference leads from compare_methods.py hold on data that was not looked at when they were spotted?

Fixed before running (16 Dec, about 13:20): the two methods are fit_fisher (how much of the image brightness the mask explains) and
shape_thickness_cv (even membrane thickness); one run; nothing chosen from the result. The 5 labelled tomograms are not used.
Data, vesicles, the 42 unlabelled tomograms:
  given    the 8 given masks                 truth = Dice with the vote of the given masks (the vote contains the mask itself)
  own      masks from 11 models we trained   truth = the same vote (real model mistakes, not planted damage)
and SynapseNet (another microscope, 55 tomograms, real labels), own model masks, fit_fisher only (labels there are filled vesicles, so
membrane thickness means nothing).
Scores are read where saved (fit_fisher and the other overnight one-mask checks: data/_work/dayrun/base, overnight design tables);
shape_thickness_cv is computed here exactly as in sweep-vesicles/features.py (mask only).
usage (repo root): uv run workspaces/will/pick-best/unseen_check.py     -> unseen_check.csv, unseen_rows.csv
"""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd, scipy.ndimage as ndi

H = Path(__file__).resolve().parent; R = H.parents[2]
sys.path.insert(0, str(R / "workspaces/will/dayrun/e1"))
Q2D = np.zeros((3, 3, 3), bool); Q2D[1] = True
LEADS = ["fit_fisher", "shape_thickness_cv"]
OTHERS = ["fit_self", "fit_edge", "fit_tex", "cond_dark", "shape_frag", "shape_zjump"]      # the overnight one-mask checks, for scale


def thickness_cv(M):
    edt = ndi.distance_transform_edt(M, sampling=[1e3, 1, 1])
    t = edt[M & (edt >= ndi.maximum_filter(edt, footprint=Q2D))]
    return float(-t.std() / (t.mean() + 1e-6)) if len(t) else np.nan


def one_case(c):
    from sam_checks import volume
    _, masks = volume(c, "vesicle")
    return [dict(mask_id=k, case=c, source=s, shape_thickness_cv=thickness_cv(m > 0)) for k, (s, m) in masks.items()]


def summary(D, col, truth="quality", nb=1000):
    """order inside a volume (Spearman), Dice lost by the pick, each volume once; 95% interval from redrawing volumes"""
    rho, lost, rnd = [], [], []
    for _, g in D.groupby("case"):
        g = g.dropna(subset=[col])
        if len(g) < 3 or g[col].nunique() < 2: continue
        rho.append(g[col].rank().corr(g[truth].rank())); lost.append(g[truth].max() - g[truth][g[col].idxmax()]); rnd.append(g[truth].max() - g[truth].mean())
    rho, lost, rnd = map(np.array, (rho, lost, rnd)); rng = np.random.default_rng(0)
    b = [rho[rng.integers(0, len(rho), len(rho))].mean() for _ in range(nb)]
    return dict(volumes=len(rho), order=rho.mean(), lo=np.quantile(b, .025), hi=np.quantile(b, .975), dice_lost=lost.mean(), random_lost=rnd.mean(),
                share_positive=(rho > 0).mean())


if __name__ == "__main__":
    split = json.load(open(R / "data/_work/overnight/t1/split.json"))
    cases = sorted(c for c, v in split.items() if v["dataset"] == "ves" and v["part"] in ("loop", "sealed")); assert len(cases) == 42
    with ProcessPoolExecutor(16) as ex:
        T = pd.DataFrame([r for rows in ex.map(one_case, cases) for r in rows]).set_index("mask_id")
    T = T.join(pd.read_csv(R / "data/_work/dayrun/truth.csv").set_index("mask_id")["quality"])
    base = {}
    for c in cases: base.update(json.load(open(R / f"data/_work/dayrun/base/{c}.json")))
    S = pd.read_csv(R / "workspaces/will/overnight/design/scores.csv.gz").query("n_others == 0 and status == 'ok'").pivot(index="mask_id", columns="technique", values="value")
    for k in ["fit_fisher", *OTHERS, "agree_median"]:
        T[k] = [base[i].get(k) if i in base else (S.at[i, k] if i in S.index and k in S else np.nan) for i in T.index]
    T = T.astype({k: float for k in ["fit_fisher", *OTHERS, "agree_median"]})
    T.to_csv(H / "unseen_rows.csv")
    rows = []
    for src, name in (("given", "vesicles, 8 given masks (truth = vote)"), ("track1", "vesicles, our 11 model masks (truth = vote of the given)")):
        D = T[T.source == src].reset_index()
        for k in [*LEADS, *OTHERS, "agree_median"]:
            if D[k].notna().any(): rows.append(dict(data=name, method=k, **summary(D, k)))
    so = pd.read_csv(R / "workspaces/will/overnight/design_outside/scores.csv.gz").query("n_others == 0 and status == 'ok'").pivot(index="mask_id", columns="technique", values="value")
    mo = pd.read_csv(R / "workspaces/will/overnight/design_outside/masks.csv.gz").set_index("mask_id")
    D = mo[mo.truth_kind == "label"].join(so).reset_index()
    for k in ["fit_fisher", *OTHERS]:
        if k in D: rows.append(dict(data="SynapseNet, our model masks (real labels)", method=k, **summary(D, k, "true_quality")))
    O = pd.DataFrame(rows); O.to_csv(H / "unseen_check.csv", index=False)
    pd.set_option("display.width", 220); print(O.round(3).to_string(index=False))
