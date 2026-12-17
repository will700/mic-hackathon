# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs", "scikit-image", "scikit-learn", "onnxruntime", "mrcfile"]
# ///
"""Does the Accept of judge v6 hold on masks from models it has not seen? The old judge and v6 on exactly the same draws, side by side.

The draws, the truth and the line for "bad" are those of Will's day run, imported and not copied: workspaces/will/dayrun/e23/accept_lamella.py
(lamella, our 8 models) and e22/accept_real.py with e22/analyse.py (volumes, our 11 models). Old = judge_with_reference_accept, the judge in the
app until 16 Dec. New = v6 as the app has it (commit 24a99094 of workspaces/yoel/judge-audit/judge_v6.py, the same maths). Dev images only. Nothing is tuned on the result.

    uv run workspaces/yoel/judge-v6/own_models.py run lamella|vesicle|placenta WORKERS    one file for each image in out/
    uv run workspaces/yoel/judge-v6/own_models.py report                                  out/report.md
    uv run workspaces/yoel/judge-v6/own_models.py try                                     a dry run on a laptop: damaged copies of the given masks stand in for ours
"""
import glob, importlib.util, json, os, pathlib, sys, time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; REPO = HERE.parents[2]; OUT = HERE / "out"; DAY = REPO / "workspaces/will/dayrun"
WEIGHTS = next((d for d in (REPO / "data/_work/dayrun/reference", REPO / "data/_work/judge-weights") if (d / "ves_loop_u2d_s0.onnx").is_file()), None)
MODES = ("cautious", "balanced", "lenient")


def module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path); m = importlib.util.module_from_spec(spec); sys.modules[path.stem] = m; spec.loader.exec_module(m); return m


def judges():
    assert WEIGHTS, "the model files are not here"
    os.environ["MASKCHECK_MODELS"] = os.environ["REF_WEIGHTS"] = str(WEIGHTS); sys.path.insert(0, str(DAY / "reference"))
    import judge_with_reference as old
    sys.path.insert(0, str(REPO / "shared/app"))
    from mask_inbox import judge  # the one that the app ships: v7 since 17 Dec, which accepts by the same limits as v6. It is called v6 in the results
    return {"old": old.judge_with_reference_accept, "v6": judge.load(judge.DEFAULT)}


def stand_in(given, fam):  # only for "try"
    rng = np.random.default_rng(0); out = {}
    for k, r in enumerate(fam):
        m = list(given.values())[k % len(given)].copy(); a = tuple(slice(int(s := rng.integers(0, n // 2)), s + n // 6) for n in m.shape); m[a] = 0; out[r] = m
    return out


def draws(ds, case, pretend=False):
    """(image, {name: mask}, [(configuration, names)], {name: quality} or None, part)"""
    if ds == "lamella":
        L = module(DAY / "e23/accept_lamella.py"); img, given, own, truth = L.load(case)
        if pretend: own = stand_in(given, [f"{case}/{r}" for r in L.LREC])
        o, g, rng = sorted(own), sorted(given), np.random.default_rng(int(case[4:]))
        [rng.choice(o) for _ in range(2)]  # e23 draws two single masks first. They are never accepted, so they are not judged here
        cfg = [("rand3", list(rng.choice(o, 3, replace=False))) for _ in range(3)] + [("seeds3", [f"{case}/{r}" for r in ("l_s0", "l_s1", "l_short")]), ("all8", o), ("given3", g)]
        cfg += [("g2o1", list(rng.choice(g, 2, replace=False)) + [str(rng.choice(o))]) for _ in range(2)]
        masks = {**given, **own}; return img, masks, cfg, {k: float((m == truth).mean()) for k, m in masks.items()}, "dev"
    A = module(DAY / "e22/accept_real.py")
    if pretend:
        import tifffile
        d, ext = A.SRC[ds]; img = tifffile.imread(REPO / d / f"image/{case}{ext}"); given = {f"{case}/given_{k}": tifffile.imread(f) > 0 for k, f in enumerate(sorted(glob.glob(str(REPO / d / f"segmentations/{case}_pred_*"))))}
        own, part = stand_in(given, [f"{case}/{r}" for r in (*A.FAM, "a", "b")]), "sealed"
    else:
        img, given, own, part, _ = A.load(case, ds)
    return img, {**given, **own}, A.configs(case, given, own, part) + [("given", sorted(given))], None, part


def one(job):
    ds, case, pretend = job; f = OUT / ds / f"{case}.json"
    if f.exists(): return
    J = judges(); img, masks, cfg, acc, part = draws(ds, case, pretend); rows = []
    sys.modules["torch"] = None  # so that the old judge uses the same files as the app, and not the torch ones
    for name, ids in cfg[:: 4 if pretend else 1]:
        for who, judge in J.items():
            began = time.time(); out = judge(img, [masks[k] for k in ids], ds); top = int(np.argmax([m["rank_score"] for m in out["masks"]]))
            rows.append(dict(config=name, who=who, ids=list(map(str, ids)), top=str(ids[top]), verdict=out["verdict"], seconds=round(time.time() - began, 1)))
    f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(dict(case=case, part=part, acc=acc, rows=rows))); print(ds, case, len(rows), flush=True)


def report():
    import pandas as pd
    lines = ["# Accept on masks from our own models: the old judge and v6 on the same draws", "",
             "Bad, each image or volume sequence counted once, with 95% from redrawing them; in brackets the plain share of the accepted draws. Same lines as Will's E23 (lamella: worst quarter of the given masks) and E22 (volumes: E.fair_line).", ""]
    for ds in ("lamella", "vesicle", "placenta"):
        files = [json.loads(pathlib.Path(f).read_text()) for f in sorted(glob.glob(str(OUT / ds / "*.json")))]
        if not files: continue
        if ds == "lamella":
            CL = module(DAY / "e23/accept_lamella.py").CL; q = {k: v for d in files for k, v in d["acc"].items()}
            line = float(np.quantile([v for k, v in q.items() if "/model_" in k], .25)); lows = (("below 99% right", .99),)
        else:
            sys.path.insert(0, str(DAY)); import evaluate as E
            q = E.truth_table().set_index("mask_id").quality.to_dict(); line = E.fair_line(ds); CL = {}; lows = (("below 0.75", .75), ("below 0.70", .70))
        R = pd.DataFrame([dict(case=d["case"], group=CL.get(d["case"], d["case"]), config=r["config"], who=r["who"], q=q.get(r["top"], np.nan), top=r["top"], seconds=r["seconds"], **{m: r["verdict"][m] == "accept" for m in MODES}, back=r["verdict"]["balanced"] == "reject")
                          for d in files if d["part"] != "labelled" for r in d["rows"]])
        lines += [f"## {ds}: {R.case.nunique()} images, bad = below {line:.4f}", "", "| masks | mode | judge | accepted | bad among them | " + " | ".join(n for n, _ in lows) + " |", "|---|---|---|---|---|" + "---|" * len(lows)]
        for cfg in [c for c in ("given3", "given", "one", "two", "rand3", "seeds3", "fam3", "all8", "all11", "g2o1") if (R.config == c).any()]:
            for m in MODES:
                for who in ("old", "v6"):
                    g = R[(R.config == cfg) & (R.who == who)]; a = g[g[m]]
                    if len(a):
                        pv = (a.q < line).groupby(a.group).mean(); rng = np.random.default_rng(0); bs = [pv.iloc[rng.integers(0, len(pv), len(pv))].mean() for _ in range(2000)]
                        cell = f"{pv.mean():.0%} ({np.quantile(bs, .025):.0%} to {np.quantile(bs, .975):.0%}) [{(a.q < line).mean():.0%} of {len(a)}]"
                    lines.append(f"| {cfg} | {m} | {who} | {g[m].mean():.0%} of {len(g)} | {cell if len(a) else '-'} | " + " | ".join(f"{(a.q < x).mean():.0%}" if len(a) else "-" for _, x in lows) + " |")
        lines += ["", f"Quality of the mask put first, mean over all draws: " + ", ".join(f"{who} {R[R.who == who].q.mean():.4f}" for who in ("old", "v6")) + f". Seconds for one call, middle: " + ", ".join(f"{who} {R[R.who == who].seconds.median():.1f}" for who in ("old", "v6")) + ".", ""]
    (OUT / "report.md").write_text("\n".join(lines)); print("\n".join(lines))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        from multiprocessing import get_context
        ds, n = sys.argv[2], int(sys.argv[3]); os.environ.update(OMP_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2"); sys.path.insert(0, str(DAY / "e1"))
        if ds == "lamella": cases = sorted(json.loads((REPO / "shared/splits/lamella_split.json").read_text())["dev"])
        else:
            from sam_checks import cases as of; cases = of(ds)
        with get_context("spawn").Pool(n, maxtasksperchild=1) as p: list(p.imap_unordered(one, [(ds, c, False) for c in cases]))
    elif sys.argv[1] == "try":
        OUT = pathlib.Path(os.environ["TMPDIR"]) / "own-models-try"
        for job in (("lamella", "img_0004", True), ("lamella", "img_0022", True), ("vesicle", sorted(p.stem for p in (REPO / "data/cryoet/CryoET_Synaptic_Vesicle/image").iterdir())[0], True)): one(job)
        for f in sorted(OUT.rglob("*.json")): [print(f.stem, r["config"], r["who"], r["top"], r["verdict"]["balanced"], r["seconds"]) for r in json.loads(f.read_text())["rows"]]
    else:
        report()
