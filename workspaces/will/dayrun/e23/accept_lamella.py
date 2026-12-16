# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs", "scikit-image", "scikit-learn", "onnxruntime"]
# ///
"""E23 (Will's P2): the shipped judge (judge_with_reference_accept, unchanged) on lamella masks with REAL model mistakes: our 8 lamella models
(data/_work/overnight/t1/lam, each trained on the other 4 dev folds), full-size images and masks as the app reads them (our masks are half size: scaled up x2).
Configurations per dev image (seeded by image): one own mask (the judge promises nothing with 1-2 lamella masks: Review by design; 2 draws as a check),
rand3 (3 random own masks, 3 draws), seeds3 (l_s0, l_s1, l_short: one family), all8, g2o1 (2 given model masks + 1 own, 2 draws), given3 (the 3 given models: the baseline the
Accept was calibrated on). Truth = share of pixels equal to the corrected mask. Dev images only.
usage (repo root): uv run workspaces/will/dayrun/e23/accept_lamella.py run [WORKERS]   -> data/_work/dayrun/e23/<image>.json ;  ... report -> e23/report_e23.md
"""
import csv, glob, json, os, sys, time
import numpy as np, tifffile

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "../reference"))
OUT = os.environ.get("E23_OUT", os.path.join(REPO, "data/_work/dayrun/e23")); W = os.path.join(REPO, "data/_work/overnight")
SP = json.load(open(os.path.join(REPO, "shared/splits/lamella_split.json")))
FOLD = {i: int(f.split("_")[1]) for f, ids in SP["dev_folds"].items() for i in ids}; CL = {i: c["cluster_id"] for c in SP["clusters"] for i in c["ids"]}
LREC = ["l_s0", "l_s1", "l_short", "l_small", "l_lowres", "l_8bit", "l_few", "l_noaug"]
MODES = {"cautious": .05, "balanced": .10, "lenient": .20}


def load(i):
    D = "data/fibsem/"; row = {r["image_id"]: r for r in csv.DictReader(open(REPO + "/" + D + "data.csv"))}[i]
    key = {r["image_id"]: r for r in csv.DictReader(open(REPO + "/" + D + "key.csv"))}[i]
    img = tifffile.imread(f"{REPO}/{D}{row['image']}"); given = {}; truth = None
    for s in "ABCD":
        m = tifffile.imread(f"{REPO}/{D}{row['label_' + s]}")
        if key[s] == "proofread": truth = m
        else: given[f"{i}/{key[s]}"] = m
    own = {}
    for r in LREC:
        f = f"{W}/t1/lam/{i}__{r}.npz"
        if os.path.exists(f) and os.path.exists(f"{W}/t1/lam/_done_{r}_f{FOLD[i]}"):
            m = np.load(f)["label"].repeat(2, 0).repeat(2, 1)
            own[f"{i}/{r}"] = np.pad(m, [(0, a - b) for a, b in zip(truth.shape, m.shape)], mode="edge")
    return img, given, own, truth


def run_case(i):
    f = f"{OUT}/{i}.json"
    if os.path.exists(f): return
    import judge_with_reference as JR; J = getattr(JR, os.environ.get("JUDGE", "judge_with_reference_accept"))
    img, given, own, truth = load(i); allm = {**given, **own}; o, g = sorted(own), sorted(given)
    rng = np.random.default_rng(int(i[4:]))
    cfg = [("one", [str(rng.choice(o))]) for _ in range(2)] + [("rand3", list(rng.choice(o, 3, replace=False))) for _ in range(3)]
    cfg += [("seeds3", [f"{i}/{r}" for r in ("l_s0", "l_s1", "l_short")]), ("all8", o), ("given3", g)]
    cfg += [("g2o1", list(rng.choice(g, 2, replace=False)) + [str(rng.choice(o))]) for _ in range(2)]
    acc = {k: float((m == truth).mean()) for k, m in allm.items()}; rows = []
    for name, ids in cfg:
        if not all(k in allm for k in ids): continue
        t0 = time.time(); out = J(img, [allm[k] for k in ids], "lamella"); sc = [r["rank_score"] for r in out["masks"]]; top = int(np.argmax(sc))
        rows.append(dict(config=name, ids=ids, top=ids[top], acc_top=acc[ids[top]], verdict=out["verdict"], quality=[r["quality"] for r in out["masks"]], seconds=time.time() - t0))
    os.makedirs(OUT, exist_ok=True); json.dump(dict(image=i, acc=acc, rows=rows), open(f, "w")); print(i, len(rows), flush=True)


def report():
    import pandas as pd
    R, A = [], []
    for f in glob.glob(f"{OUT}/*.json"):
        d = json.load(open(f))
        A += [dict(image=d["image"], mask=k, acc=v) for k, v in d["acc"].items()]
        for r in d["rows"]:
            R.append(dict(image=d["image"], seq=CL[d["image"]], config=r["config"], top=r["top"].split("/")[1], acc=r["acc_top"], **{m: r["verdict"][m] == "accept" for m in MODES}))
    R, A = pd.DataFrame(R), pd.DataFrame(A)
    gm = A[A["mask"].str.contains("/model_")]; line = gm.acc.quantile(.25)
    out = [f"# E23: the shipped judge's Accept on lamella masks with real model mistakes ({R.image.nunique()} dev images, {R.seq.nunique()} sequences)", "",
           f"Bad = the accepted (top) mask's share of pixels equal to the corrected mask is below {line:.4f}, the worst quarter of the 3 given model masks (as the Accept was calibrated). "
           "Bad among accepted: per sequence (mean of each sequence's bad share among its accepts), interval from redrawing sequences. Calibration claim (given3, cross-fitted): balanced 5.9% bad.", "",
           f"Own model masks: {(A[~A['mask'].str.contains('/model_|proofread')].acc < line).mean():.0%} are below the line (given model masks: 25% by definition); below 99% right: own {(A[~A['mask'].str.contains('/model_|proofread')].acc < .99).mean():.0%}, given models {(gm.acc < .99).mean():.0%}.", "",
           "| configuration | draws | mode (target) | accepted | bad among accepted, per sequence | per draw | below 99% right, per draw |", "|---|---|---|---|---|---|---|"]
    for cfg in ["one", "given3", "rand3", "seeds3", "all8", "g2o1"]:
        g = R[R.config == cfg]
        if not len(g): continue
        for m, t in MODES.items():
            a = g[g[m]].assign(b=lambda x: x.acc < line)
            if len(a):
                pv = a.groupby("seq").b.mean(); rng = np.random.default_rng(0); bs = [pv.iloc[rng.integers(0, len(pv), len(pv))].mean() for _ in range(2000)]
                cell = f"{pv.mean():.1%} ({np.quantile(bs, .025):.1%} to {np.quantile(bs, .975):.1%}), {a.seq.nunique()} seq"; pd_ = f"{a.b.mean():.1%}"
            else: cell, pd_ = "-", "-"
            ab = f"{(a.acc < .99).mean():.1%}" if len(a) else "-"
            out.append(f"| {cfg} | {len(g)} | {m} ({t:.0%}) | {g[m].mean():.0%} | {cell} | {pd_} | {ab} |")
    w = R[R.balanced & R.config.isin(["rand3", "seeds3", "all8", "g2o1"])].sort_values("acc").head(10)
    out += ["", "10 worst accepted (balanced, own-mask configurations):", ""] + [f"- {r.image} ({r.seq}) {r.config}, top {r.top}: {r.acc:.4f}" for r in w.itertuples()]
    txt = "\n".join(out); open(os.path.join(HERE, f"report_{os.path.basename(OUT)}.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        from multiprocessing import Pool
        with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 8) as p: list(p.imap_unordered(run_case, sorted(FOLD)))
    elif sys.argv[1] == "case": run_case(sys.argv[2])
    else: report()
