# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "tifffile", "imagecodecs", "scikit-image", "scikit-learn", "onnxruntime"]
# ///
"""E52: judge v6 with ONE lamella mask (judge_v6._few_lamella: mean of five standardised shape and edge features; the order needs no weights) claims
AUROC 0.887 for spotting bad masks. The day run's bar: 'loose pieces' (shape_frag) 0.84 on the same task. Recheck: the 3 given model masks of the
132 dev images, one at a time (396 masks); bad = worst quarter by pixel accuracy against the proofread mask, pooled (as
workspaces/yoel/pillar-combos/given_models_check.py). AUROC with a 95% interval from redrawing milling sequences. Rules: v6 as it is, its physics
part, its edge part, and shape_frag alone (checks.shape_frag value as v6 computes it).
usage (repo root): uv run workspaces/will/dayrun/e52/one_lamella_v6.py [workers]"""
import csv, json, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd, tifffile
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/yoel/judge-audit"))


def one(args):
    row, key_row = args
    import judge_v6 as J
    from mask_inbox.judge import checks
    root = os.path.join(REPO, "data/fibsem"); img = tifffile.imread(os.path.join(root, row["image"]))
    ms = {key_row[s]: tifffile.imread(os.path.join(root, row[f"label_{s}"])) for s in "ABCD"}
    truth = ms.pop("proofread"); out = []
    for k in sorted(ms):
        o = J._few_lamella(img, [ms[k]], use_models=False)["masks"][0]
        img_h, ms_h, _, _ = J._prepare(img, [ms[k]], J.CFG["lamella"]["down"], binary=False, iqr_norm=False)
        ctx = checks.features(img_h, J.CFG["lamella"]["spacing"])
        frag = float(checks.shape_frag(ms_h[0], ctx, frag=[1, 2, 4], fg=[2])["value"])
        out.append(dict(image=row["image_id"], model=k, acc=float((ms[k] == truth).mean()), v6=o["rank_score"],
                        physics=o["pillars"]["physics"]["score"], edge=o["pillars"]["image_fit"]["score"], shape_frag=frag))
    return out


def auroc(s, bad):
    from scipy.stats import rankdata
    r = rankdata(-np.asarray(s)); nb = bad.sum(); ng = len(bad) - nb
    return float((r[bad].sum() - nb * (nb + 1) / 2) / (nb * ng)) if nb and ng else np.nan


if __name__ == "__main__":
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    split = json.load(open(os.path.join(REPO, "shared/splits/lamella_split.json"))); dev = sorted(split["dev"]); assert len(dev) == 132
    seq = {i: c["cluster_id"] for c in split["clusters"] for i in c["ids"]}
    data = {r["image_id"]: r for r in csv.DictReader(open(os.path.join(REPO, "data/fibsem/data.csv")))}
    key = {r["image_id"]: r for r in csv.DictReader(open(os.path.join(REPO, "data/fibsem/key.csv")))}
    with ProcessPoolExecutor(workers) as ex: R = pd.DataFrame([r for rs in ex.map(one, [(data[i], key[i]) for i in dev]) for r in rs])
    R["seq"] = R.image.map(seq); R.to_csv(os.path.join(HERE, "e52_rows.csv"), index=False)
    bad = (R.acc < R.acc.quantile(.25)).to_numpy(); g = R.seq.to_numpy(); u = np.unique(g); ix = {k: np.flatnonzero(g == k) for k in u}; rng = np.random.default_rng(0)
    B = [b for b in (np.concatenate([ix[k] for k in rng.choice(u, len(u))]) for _ in range(2000)) if 0 < bad[b].sum() < len(b)]
    out = ["# E52 tables: spotting the worst quarter of single given lamella model masks", "", f"{len(R)} masks, {len(u)} sequences; bad = accuracy below {R.acc.quantile(.25):.4f}.", "",
           "| rule | AUROC (95% interval, sequences redrawn) |", "|---|---|"]
    X = {k: R[k].to_numpy() for k in ("v6", "physics", "edge", "shape_frag")}
    boot = {k: np.array([auroc(v[b], bad[b]) for b in B]) for k, v in X.items()}
    for k, v in X.items(): out.append(f"| {k} | {auroc(v, bad):.3f} ({np.quantile(boot[k], .025):.3f} to {np.quantile(boot[k], .975):.3f}) |")
    d = boot["v6"] - boot["shape_frag"]; out += ["", f"v6 minus shape_frag: {auroc(X['v6'], bad) - auroc(X['shape_frag'], bad):+.3f} ({np.quantile(d, .025):+.3f} to {np.quantile(d, .975):+.3f})"]
    txt = "\n".join(out); open(os.path.join(HERE, "report_e52_tables.md"), "w").write(txt); print(txt)
