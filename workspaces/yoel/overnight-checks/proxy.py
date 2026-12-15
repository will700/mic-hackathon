# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy","pandas","scipy","tifffile","imagecodecs"]
# ///
"""Can agreement stand in for the truth on the unlabelled 3D volumes?
1. For every technique that does not use the other candidates: within-volume Spearman with agreement on the unlabelled volumes, against
   within-volume Spearman with the true Dice on the labelled ones. If the two columns line up, the unlabelled volumes can be used to test techniques.
2. How many masks does agreement need? Random subsets of 2..n candidates, labelled volumes only.
Run from the repo root: uv run workspaces/yoel/overnight-checks/proxy.py"""
import glob, itertools, os
import numpy as np, pandas as pd, tifffile
from concurrent.futures import ProcessPoolExecutor
from scipy.stats import spearmanr
W = "workspaces/will/"
def within(d, a, b): return np.array([spearmanr(g[a], g[b]).statistic for _, g in d.groupby("case") if g[a].nunique() > 1])
def table(title, un, la, truth, proxy, cols):
    out = []
    for c in cols:
        if c not in un or c not in la: continue
        u, t, p = within(un, c, proxy), within(la, c, truth), within(la, c, proxy)
        if len(u) and len(t): out.append((c, u.mean(), u.std() / len(u) ** .5, t.mean(), p.mean()))
    T = pd.DataFrame(out, columns=["technique", "unlab_vs_agree", "se", "lab_vs_truth", "lab_vs_agree"]).sort_values("unlab_vs_agree", ascending=False)
    print(f"\n{title}: {un.case.nunique()} unlabelled, {la.case.nunique()} labelled; proxy {proxy} vs truth on labelled {within(la, proxy, truth).mean():.2f}")
    print(T.round(2).to_string(index=False))
    print("do the two columns rank the techniques alike? rho", round(spearmanr(T.unlab_vs_agree, T.lab_vs_truth).statistic, 2), " n", len(T))
def dice(a, b): return 2 * np.logical_and(a, b).sum() / (a.sum() + b.sum())
def pair(j):
    ds, case = j
    if ds == "ves":
        f = sorted(glob.glob(f"data/cryoet/**/segmentations/{case}_pred_*.tif*", recursive=True)); g = glob.glob(f"data/cryoet/**/sample_groundtruth/{case}_gt.tif*", recursive=True)
    else:
        f = sorted(x for x in glob.glob(f"data/placenta/**/segmentations/*{case}*", recursive=True) if os.path.isfile(x)); g = [x for x in glob.glob(f"data/placenta/**/sample_groundtruth/*{case}*", recursive=True) if os.path.isfile(x)]
    s = 1 if ds == "ves" else 2
    rd = lambda p: tifffile.imread(p)[::s, ::s, ::s] > 0
    C = [rd(x) for x in f]; G = rd(g[0]); n = len(C); P = np.eye(n)
    for a, b in itertools.combinations(range(n), 2): P[a, b] = P[b, a] = dice(C[a], C[b])
    return ds, case, P, np.array([dice(c, G) for c in C])
if __name__ == "__main__":
    v = pd.read_csv(W + "sweep-vesicles/results/rows_bounds.csv"); v = v[v.kind == "real"]; vl = pd.read_csv(W + "sweep-vesicles/results/gt_rows.csv")
    table("VESICLES", v, vl, "dice_true", "agree_median_dice", [c for c in v if c.startswith(("shape_", "img_", "z_"))])
    p = pd.read_csv(W + "sweep-placenta/out/real_signals.csv"); pl = pd.read_csv(W + "sweep-placenta/out/gt_check_rows.csv"); p = p[~p.case.isin(pl.case)]
    table("PLACENTA", p, pl, "true_dice", "dice_loo_vote3", "fisher_int otsu_int bhatt_int fisher_tex otsu_tex edge_grad edge_step surf_vol flat_face curv_std sphere_cap log_comps log_holes largest_frac flicker skel_end skel_branch mean_depth vol".split())
    jobs = [("ves", c) for c in vl.case.unique()] + [("pla", c) for c in pl.case.unique()]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(pair, jobs))
    rng = np.random.default_rng(0)
    for ds in ("ves", "pla"):
        print(f"\n{ds}: masks in the pool -> share of pairs put in the right order | quality lost by taking the top mask | same for a random mask")
        for k in (2, 3, 4, 5, 6, 8, 10):
            o, l, rl = [], [], []
            for d, c, P, t in R:
                if d != ds or k > len(t): continue
                for _ in range(200):
                    s = rng.choice(len(t), k, replace=False); Q = P[np.ix_(s, s)]; a = np.array([np.median(np.delete(Q[i], i)) for i in range(k)]); y = t[s]
                    for i, j in itertools.combinations(range(k), 2):
                        if abs(y[i] - y[j]) > 1e-6: o.append(.5 if a[i] == a[j] else (a[i] > a[j]) == (y[i] > y[j]))
                    l.append(y.max() - y[np.flatnonzero(a == a.max())].mean()); rl.append(y.max() - y.mean())
            if o: print(f"  {k:2d}: {np.mean(o):.0%} | {np.mean(l):.3f} | {np.mean(rl):.3f}")
