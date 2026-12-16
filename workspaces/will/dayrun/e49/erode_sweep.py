# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "tifffile", "imagecodecs", "scikit-image", "scikit-learn", "onnxruntime"]
# ///
"""E49: judge v6 says it lifts 'corrected lamella mask first' on the 19 16-bit dev images (6 milling sequences) from 24% to 70% per sequence, with
erode_r = 3 on 16-bit images (erode_r = 0 on 8-bit). E21 found no check above luck on 16-bit when chosen in folds (14%). Is the gain a property of the
method, or of the one setting chosen on these 6 sequences? judge_v6 imported unchanged; only _energy_v6's erode_r is forced to 0..5 (monkeypatch), and
the whole judge (4 given masks, same deterministic slot shuffle as workspaces/yoel/judge-audit/eval_suite.py) is run on all 132 dev images.
Per image: is the proofread mask first. Per sequence with a 95% interval from redrawing sequences. No holdout image is read.
usage (repo root): uv run workspaces/will/dayrun/e49/erode_sweep.py [workers]"""
import csv, json, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd, tifffile
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/yoel/judge-audit"))
RS = (0, 1, 2, 3, 4, 5)


def one(args):
    row, key_row = args
    import judge_v6 as J
    orig = J._energy_v6
    root = os.path.join(REPO, "data/fibsem"); img = tifffile.imread(os.path.join(root, row["image"]))
    slots = "ABCD"; raw = [tifffile.imread(os.path.join(root, row[f"label_{s}"])) for s in slots]; roles = [key_row[s] for s in slots]
    perm = np.random.default_rng(int(row["image_id"].split("_")[1]) * 7919 + 13).permutation(4)
    ms = [raw[i] for i in perm]; rl = [roles[i] for i in perm]; p = rl.index("proofread"); out = {}
    for r in RS + ("as shipped",):
        if r == "as shipped": J._energy_v6 = orig
        else: J._energy_v6 = (lambda R: (lambda img_iqr, ms_, erode_r=3: orig(img_iqr, ms_, erode_r=R)))(r)
        o = J.judge_v6(img, ms, "lamella"); top = int(np.argmax([m["rank_score"] for m in o["masks"]]))
        out[str(r)] = int(top == p)
    J._energy_v6 = orig
    return row["image_id"], out


if __name__ == "__main__":
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    split = json.load(open(os.path.join(REPO, "shared/splits/lamella_split.json"))); dev = sorted(split["dev"]); assert len(dev) == 132
    seq = {i: c["cluster_id"] for c in split["clusters"] for i in c["ids"]}; bits = {i: c["bits"] for c in split["clusters"] for i in c["ids"]}
    data = {r["image_id"]: r for r in csv.DictReader(open(os.path.join(REPO, "data/fibsem/data.csv")))}
    key = {r["image_id"]: r for r in csv.DictReader(open(os.path.join(REPO, "data/fibsem/key.csv")))}
    with ProcessPoolExecutor(workers) as ex: res = list(ex.map(one, [(data[i], key[i]) for i in dev]))
    R = pd.DataFrame([dict(image=i, seq=seq[i], bits=bits[i], setting=k, first=v) for i, o in res for k, v in o.items()])
    R.to_csv(os.path.join(HERE, "e49_rows.csv"), index=False)
    rng = np.random.default_rng(0); out = ["# E49 tables: corrected lamella mask first, judge v6 with erode_r forced", "",
                                           "| bits | erode_r | images | per image | per sequence (95% interval) |", "|---|---|---|---|---|"]
    for (b, s), g in R.groupby(["bits", "setting"]):
        ps = g.groupby("seq")["first"].mean().values; bs = [rng.choice(ps, len(ps)).mean() for _ in range(2000)]
        out.append(f"| {b} | {s} | {len(g)} | {g['first'].mean():.1%} | {ps.mean():.1%} ({np.percentile(bs, 2.5):.1%} to {np.percentile(bs, 97.5):.1%}) |")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e49_tables.md"), "w").write(txt); print(txt)
