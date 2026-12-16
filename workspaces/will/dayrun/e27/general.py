# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy"]
# ///
"""E27 (test queue: general-judge-unchanged-on-outside-data): one judge for an object nobody described, no numbers fitted per object.
  3+ masks: median overlap with the others (agree_median).   1-2 masks: mean of exp(shape_frag) (1 / (1 + loose pieces per 10^4 px)) and clip(fit_edge, 0, 1)
  (borders on real edges, relative to the image's 90th-percentile edge). Fixed scales, so one case alone gets a score; always Review.
Scored from the overnight check tables (the same functions in workspaces/will/overnight/techniques.py, run on every mask): SynapseNet (55 volumes, real labels),
MitoEM (21 volumes, real labels), and lamella / vesicles / placenta as if unknown (truth: corrected mask / vote / label as in those tables).
Spot = AUROC for the worst quarter of masks (pooled per dataset); order = Spearman inside a volume; 95% intervals from redrawing volumes (lamella: sequences).
Also the batch-relative version D8 used (each check centred and scaled on the dataset's own values, label-free) for comparison.
usage (repo root): uv run workspaces/will/dayrun/e27/general.py  -> e27/report_e27.md"""
import json, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
OV = os.path.join(REPO, "workspaces/will/overnight")
SP = json.load(open(os.path.join(REPO, "shared/splits/lamella_split.json"))); SEQ = {i: c["cluster_id"] for c in SP["clusters"] for i in c["ids"]}


def auroc(s, bad):
    s, bad = np.asarray(s, float), np.asarray(bad, bool); n1, n0 = bad.sum(), (~bad).sum()
    if not n1 or not n0: return np.nan
    r = pd.Series(-s).rank().values; return (r[bad].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def order(d, col):
    return d.groupby("case").apply(lambda g: g[col].rank().corr(g.q.rank()) if g[col].nunique() > 1 and g.q.nunique() > 1 else np.nan, include_groups=False)


def load(folder):
    M = pd.read_csv(f"{OV}/{folder}/masks.csv.gz").merge(pd.read_csv(f"{OV}/{folder}/cases.csv.gz")[["case", "dataset", "part"]], on="case")
    S = pd.read_csv(f"{OV}/{folder}/scores.csv.gz").query("status == 'ok'")
    W = S.pivot_table(index=["mask_id", "n_others"], columns="technique", values="value").reset_index()
    return M, W


def z(x):
    med = np.nanmedian(x); iqr = np.nanpercentile(x, 75) - np.nanpercentile(x, 25); return np.clip((x - med) / (iqr if iqr > 0 else np.nanstd(x) + 1e-9), -6, 6)


rows = []
for folder in ["design_outside", "design_mito", "design"]:
    M, W = load(folder)
    for ds, Md in M.groupby("dataset"):
        Md = Md.rename(columns={"true_quality": "q"})
        one = Md.merge(W[W.n_others == 0][["mask_id", "shape_frag", "fit_edge"]], on="mask_id")
        one["gen"] = (np.exp(one.shape_frag) + one.fit_edge.clip(0, 1)) / 2; one["gen_z"] = (z(one.shape_frag.values) + z(one.fit_edge.values)) / 2
        many_n = W.n_others.max(); several = Md.merge(W[W.n_others == many_n][["mask_id", "agree_median"]], on="mask_id")
        three = Md.merge(W[W.n_others == 2][["mask_id", "agree_median"]], on="mask_id")
        grp = (lambda d: d.case.map(SEQ)) if ds == "lamella" else (lambda d: d.case)
        for name, d, col in (("1 mask (fixed scales)", one, "gen"), ("1 mask (batch-relative, as D8)", one, "gen_z"), ("3 masks (2 others)", three, "agree_median"),
                             (f"all masks ({many_n} others)", several, "agree_median")):
            d = d.dropna(subset=[col]); cut = d.q.quantile(.25); bad = (d.q < cut).values
            g = grp(d).values; u = np.unique(g); rng = np.random.default_rng(0); ix = {k: np.flatnonzero(g == k) for k in u}
            B = [np.concatenate([ix[k] for k in rng.choice(u, len(u))]) for _ in range(1000)]
            sp = auroc(d[col], bad); bs = [auroc(d[col].values[b], bad[b]) for b in B]
            o = order(d, col); og = o.groupby(o.index.map(SEQ) if ds == "lamella" else o.index).mean().dropna(); ob = [og.sample(len(og), replace=True, random_state=k).mean() for k in range(1000)]
            rows.append(dict(dataset=ds, units=len(u), masks=len(d), judge=name, spot=f"{sp:.2f} ({np.nanquantile(bs, .025):.2f} to {np.nanquantile(bs, .975):.2f})",
                             order=f"{og.mean():.2f} ({np.quantile(ob, .025):.2f} to {np.quantile(ob, .975):.2f})"))
R = pd.DataFrame(rows)
txt = "# E27: a general judge with no object settings (spot = AUROC worst quarter; order = Spearman inside a volume; 95% by redrawing volumes or sequences)\n\n" + R.to_markdown(index=False)
open(os.path.join(HERE, "report_e27.md"), "w").write(txt); print(txt)

# ---- the masks we were given (the product case): lamella's 3 given model masks (design table), 3D given masks (day-run caches, truth = vote; labelled apart)
import sys
sys.path.insert(0, os.path.join(HERE, "..")); import evaluate as E  # noqa: E402
Q = E.truth_table(); X = E.load_checks(); out2 = []
M, W = load("design")
lam = M[M.source.str.startswith("model_")].rename(columns={"true_quality": "q"}).merge(W[W.n_others == 0][["mask_id", "shape_frag", "fit_edge"]], on="mask_id")
lam["case_u"] = lam.case.map(SEQ)
G = {"lamella": lam.assign(gen=(np.exp(lam.shape_frag) + lam.fit_edge.clip(0, 1)) / 2)}
for ds in ["vesicle", "placenta"]:
    d = Q[(Q.dataset == ds) & (Q.source == "given")].merge(X[["shape_frag", "fit_edge"]], left_on="mask_id", right_index=True).rename(columns={"quality": "q"})
    for part, dd in (("loop+sealed, vote", d[d.part != "labelled"]), ("labelled, vote", d[d.part == "labelled"])):
        G[f"{ds} ({part})"] = dd.assign(gen=(np.exp(dd.shape_frag) + dd.fit_edge.clip(0, 1)) / 2, case_u=dd.case)
for name, d in G.items():
    d = d.dropna(subset=["gen"]); bad = (d.q < d.q.quantile(.25)).values; g = d.case_u.values; u = np.unique(g); rng = np.random.default_rng(0)
    ix = {k: np.flatnonzero(g == k) for k in u}; B = [np.concatenate([ix[k] for k in rng.choice(u, len(u))]) for _ in range(1000)]
    bs = [auroc(d.gen.values[b], bad[b]) for b in B]; o = order(d, "gen"); og = o.groupby(o.index.map(SEQ) if name == "lamella" else o.index).mean().dropna()
    out2.append(dict(given_masks=name, units=len(u), masks=len(d), spot=f"{auroc(d.gen, bad):.2f} ({np.nanquantile(bs, .025):.2f} to {np.nanquantile(bs, .975):.2f})", order=f"{og.mean():.2f}"))
txt2 = "\n\n## The masks we were given, one at a time (the general one-mask score, fixed scales)\n\n" + pd.DataFrame(out2).to_markdown(index=False)
open(os.path.join(HERE, "report_e27.md"), "a").write(txt2); print(txt2)
