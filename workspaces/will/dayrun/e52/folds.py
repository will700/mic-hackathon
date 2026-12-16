# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "tifffile", "imagecodecs", "scikit-image", "scikit-learn", "onnxruntime"]
# ///
"""E52b: E52 with judge v6's one-mask lamella scales fitted in folds. The five raw features are computed exactly as judge_v6._few_lamella does; for each
of the 5 dev folds (shared/splits/lamella_split.json) the median and interquartile range of each feature are fitted on the masks of the other 4 folds,
and the held-out fold is scored as v6 does (mean of z-scores clipped to +-4). AUROC for the worst quarter (pooled), sequences redrawn.
usage (repo root): uv run workspaces/will/dayrun/e52/folds.py [workers]"""
import csv, json, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd, tifffile
import scipy.ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/yoel/judge-audit")); sys.path.insert(0, HERE)
F = ["frag_nocrk", "loose_lam", "loose_pt", "holes", "edge_sm"]


def one(args):
    row, key_row = args
    import judge_v6 as J
    from mask_inbox.judge import checks
    root = os.path.join(REPO, "data/fibsem"); img = tifffile.imread(os.path.join(root, row["image"]))
    ms = {key_row[s]: tifffile.imread(os.path.join(root, row[f"label_{s}"])) for s in "ABCD"}
    truth = ms.pop("proofread"); out = []
    for k in sorted(ms):
        img_h, ms_h, ms_full, _ = J._prepare(img, [ms[k]], J.CFG["lamella"]["down"], binary=False, iqr_norm=False)
        ctx = checks.features(img_h, J.CFG["lamella"]["spacing"]); m_h, m_full = ms_h[0], ms_full[0]
        lam_area = max(int((m_h == 2).sum()), 1); hole_px = int((ndi.binary_fill_holes(m_h == 2) & (m_h != 2) & (m_h != 3)).sum())
        e = checks.fit_edge(m_h, ctx)["value"]
        out.append(dict(image=row["image_id"], model=k, acc=float((ms[k] == truth).mean()),
                        frag_nocrk=float(checks.shape_frag(m_h, ctx, frag=[1, 2, 4], fg=[2])["value"]), loose_lam=-float(checks.loose(m_full, 2)),
                        loose_pt=-float(checks.loose(m_full, 1)), holes=-float(hole_px / lam_area), edge_sm=float(e / (1.0 + e))))
    return out


def score(D, stats):
    z = np.stack([np.clip((D[f].to_numpy() - stats[f][0]) / (stats[f][1] + 1e-6), -4, 4) for f in F], 1)
    return z.mean(1)


if __name__ == "__main__":
    from one_lamella_v6 import auroc
    import judge_v6 as J
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    split = json.load(open(os.path.join(REPO, "shared/splits/lamella_split.json"))); dev = sorted(split["dev"])
    seq = {i: c["cluster_id"] for c in split["clusters"] for i in c["ids"]}; fold = {i: f for f, ids in split["dev_folds"].items() for i in ids}
    data = {r["image_id"]: r for r in csv.DictReader(open(os.path.join(REPO, "data/fibsem/data.csv")))}
    key = {r["image_id"]: r for r in csv.DictReader(open(os.path.join(REPO, "data/fibsem/key.csv")))}
    with ProcessPoolExecutor(workers) as ex: R = pd.DataFrame([r for rs in ex.map(one, [(data[i], key[i]) for i in dev]) for r in rs])
    R["seq"] = R.image.map(seq); R["fold"] = R.image.map(fold); R.to_csv(os.path.join(HERE, "e52b_rows.csv"), index=False)
    fit = lambda D: {f: (float(D[f].median()), float(D[f].quantile(.75) - D[f].quantile(.25))) for f in F}
    full = fit(R); print("stats refitted on all 396:", {f: tuple(round(x, 6) for x in v) for f, v in full.items()}); print("v6 constants:", J.LAMELLA_1M_STATS)
    R["shipped"] = score(R, J.LAMELLA_1M_STATS); R["in_folds"] = np.nan
    for f in sorted(R.fold.unique()):
        te = R.fold == f; R.loc[te, "in_folds"] = score(R[te], fit(R[~te]))
    bad = (R.acc < R.acc.quantile(.25)).to_numpy(); g = R.seq.to_numpy(); u = np.unique(g); ix = {k: np.flatnonzero(g == k) for k in u}; rng = np.random.default_rng(0)
    B = [b for b in (np.concatenate([ix[k] for k in rng.choice(u, len(u))]) for _ in range(2000)) if 0 < bad[b].sum() < len(b)]
    out = ["# E52b tables: v6 one-mask lamella scales fitted in folds", "", "| scales | AUROC (95% interval) |", "|---|---|"]
    for k in ("shipped", "in_folds"):
        v = R[k].to_numpy(); bs = np.array([auroc(v[b], bad[b]) for b in B])
        out.append(f"| {k} | {auroc(v, bad):.3f} ({np.quantile(bs, .025):.3f} to {np.quantile(bs, .975):.3f}) |")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e52b_tables.md"), "w").write(txt); print(txt)
