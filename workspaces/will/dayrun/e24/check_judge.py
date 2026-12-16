# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs", "scikit-image", "scikit-learn", "onnxruntime"]
# ///
"""E24 end to end: judge_with_reference_accept (lamella, now with Fred's one-piece rule) against overnight_judge v5, on the 4 given masks of the 132 dev
images at full size (the corrected mask among them, as in Yoel's check), and the verdicts on the 3 given models (does the rule change the Accept?).
usage (repo root): uv run workspaces/will/dayrun/e24/check_judge.py"""
import csv, json, os, sys
import numpy as np, pandas as pd, tifffile
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "../reference")); sys.path.insert(0, os.path.join(REPO, "workspaces/will/overnight/judge"))
SP = json.load(open(os.path.join(REPO, "shared/splits/lamella_split.json"))); SEQ = {i: c["cluster_id"] for c in SP["clusters"] for i in c["ids"]}
D = "data/fibsem/"


JUDGE = os.environ.get("JUDGE", "judge_with_reference_accept")


def one(i):
    import judge_with_reference as JR; J = getattr(JR, JUDGE)
    from overnight_judge import overnight_judge as V5
    row = {r["image_id"]: r for r in csv.DictReader(open(REPO + "/" + D + "data.csv"))}[i]; key = {r["image_id"]: r for r in csv.DictReader(open(REPO + "/" + D + "key.csv"))}[i]
    img = tifffile.imread(f"{REPO}/{D}{row['image']}"); M = {key[s]: tifffile.imread(f"{REPO}/{D}{row['label_' + s]}") for s in "ABCD"}
    names = sorted(M); truth = M["proofread"]; out = dict(image=i)
    for n, f in (("new", J), ("v5", V5)):
        r = f(img, [M[k] for k in names], "lamella"); out[n + "_first"] = names[int(np.argmax([x["rank_score"] for x in r["masks"]]))] == "proofread"
        g = [k for k in names if k != "proofread"]; r3 = f(img, [M[k] for k in g], "lamella"); t = g[int(np.argmax([x["rank_score"] for x in r3["masks"]]))]
        out[n + "_acc3"] = r3["verdict"]["balanced"]; out[n + "_top3_right"] = float((M[t] == truth).mean())
    return out


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(12) as p: R = pd.DataFrame(p.map(one, sorted(SP["dev"])))
    R["seq"] = R.image.map(SEQ); ps = lambda c: R.groupby("seq")[c].mean().mean()
    line = 0.9957
    txt = "\n".join(["# E24 end to end: the app's judge with and without Fred's one-piece rule (132 dev images, full size)", "",
        f"- Corrected mask first among the 4 given: new {R.new_first.mean():.1%} per image, {ps('new_first'):.1%} per sequence; v5 {R.v5_first.mean():.1%}, {ps('v5_first'):.1%}.",
        f"- 3 given models, balanced: new accepts {(R.new_acc3 == 'accept').mean():.0%} with {(R.new_top3_right[R.new_acc3 == 'accept'] < line).mean():.1%} below the strict line; "
        f"v5 {(R.v5_acc3 == 'accept').mean():.0%} with {(R.v5_top3_right[R.v5_acc3 == 'accept'] < line).mean():.1%}. Rejects: new {(R.new_acc3 == 'reject').mean():.0%}, v5 {(R.v5_acc3 == 'reject').mean():.0%}.",
        f"- Top of the 3 given models, mean share of pixels right: new {R.new_top3_right.mean():.5f}, v5 {R.v5_top3_right.mean():.5f}; images where the top changed: {(R.new_top3_right != R.v5_top3_right).sum()}."])
    open(os.path.join(HERE, "report_e24_judge.md" if JUDGE == "judge_with_reference_accept" else f"report_{JUDGE}.md"), "w").write(txt); print(txt)
