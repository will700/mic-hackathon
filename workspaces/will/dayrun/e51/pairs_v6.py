# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "tifffile", "imagecodecs", "scikit-image", "scikit-learn", "onnxruntime"]
# ///
"""E51: judge v6 orders TWO lamella masks by five shape and edge features (judge_v6._few_lamella; the reference model only draws the map) and its
docstring claims 80.1% pair accuracy. Independent recheck: all 132 dev images, the 3 given model masks (proofread mask excluded), all 3 pairs per image;
the better mask = more pixels equal to the proofread mask (ties dropped). Rules: v6 as it is (use_models=False: same order, no weights needed),
fit_edge alone (the day run's earlier 2-mask pick, 75%), and its components. Per image and per sequence (95% interval from redrawing sequences).
usage (repo root): uv run workspaces/will/dayrun/e51/pairs_v6.py [workers]"""
import csv, itertools, json, os, sys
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
    truth = ms.pop("proofread"); names = sorted(ms); acc = {k: float((ms[k] == truth).mean()) for k in names}
    out = []
    for a, b in itertools.combinations(names, 2):
        if acc[a] == acc[b]: continue
        o = J._few_lamella(img, [ms[a], ms[b]], use_models=False)
        s = [m["rank_score"] for m in o["masks"]]
        e = [m["pillars"]["image_fit"]["score"] for m in o["masks"]]
        p = [m["pillars"]["physics"]["score"] for m in o["masks"]]
        better = 0 if acc[a] > acc[b] else 1
        out.append(dict(image=row["image_id"], pair=f"{a}|{b}", v6=int(np.argmax(s) == better) if s[0] != s[1] else 0.5,
                        edge=int(np.argmax(e) == better) if e[0] != e[1] else 0.5, physics=int(np.argmax(p) == better) if p[0] != p[1] else 0.5))
    return out


if __name__ == "__main__":
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    split = json.load(open(os.path.join(REPO, "shared/splits/lamella_split.json"))); dev = sorted(split["dev"]); assert len(dev) == 132
    seq = {i: c["cluster_id"] for c in split["clusters"] for i in c["ids"]}; bits = {i: c["bits"] for c in split["clusters"] for i in c["ids"]}
    data = {r["image_id"]: r for r in csv.DictReader(open(os.path.join(REPO, "data/fibsem/data.csv")))}
    key = {r["image_id"]: r for r in csv.DictReader(open(os.path.join(REPO, "data/fibsem/key.csv")))}
    with ProcessPoolExecutor(workers) as ex: res = [r for rs in ex.map(one, [(data[i], key[i]) for i in dev]) for r in rs]
    R = pd.DataFrame(res); R["seq"] = R.image.map(seq); R["bits"] = R.image.map(bits); R.to_csv(os.path.join(HERE, "e51_rows.csv"), index=False)
    rng = np.random.default_rng(0)
    out = ["# E51 tables: the better of two given lamella model masks", "", f"{len(R)} pairs, {R.image.nunique()} images, {R.seq.nunique()} sequences.", "",
           "| images | rule | per pair | per sequence (95% interval) |", "|---|---|---|---|"]
    for sub, D in (("all", R), ("8-bit", R[R.bits == 8]), ("16-bit", R[R.bits == 16])):
        for rule in ("v6", "edge", "physics"):
            ps = D.groupby("seq")[rule].mean().values; bs = [rng.choice(ps, len(ps)).mean() for _ in range(2000)]
            out.append(f"| {sub} | {rule} | {D[rule].mean():.1%} | {ps.mean():.1%} ({np.percentile(bs, 2.5):.1%} to {np.percentile(bs, 97.5):.1%}) |")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e51_tables.md"), "w").write(txt); print(txt)
