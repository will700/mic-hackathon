# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs", "scikit-image", "scikit-learn", "onnxruntime"]
# ///
"""Test queue item judge-accept-on-all-67-volumes: the judge the app ships (judge_with_reference_accept) end to end on all 47 vesicle and 20 placenta
volumes with all their given masks, from the raw files at full size. Reports Accept / Review / Reject per dataset and mode, the labelled volumes' accepted
top (real label), agreement of the order with the draft CSVs (workspaces/will/submission-3d/, judge v5), and E19's numbers for comparison.
usage (repo root): uv run workspaces/will/dayrun/e26/all67.py run [K/N]  -> data/_work/dayrun/e26/<case>.json ;  ... report -> e26/report_e26.md"""
import glob, json, os, sys, time
import numpy as np, tifffile

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "../reference"))
OUT = os.path.join(REPO, "data/_work/dayrun/e26")
SRC = {"vesicle": ("data/cryoet/CryoET_Synaptic_Vesicle", ".tiff"), "placenta": ("data/placenta/Hackathon", ".tif")}


def vols():
    return [(ds, os.path.basename(f)[: -len(ext)]) for ds, (d, ext) in SRC.items() for f in sorted(glob.glob(f"{REPO}/{d}/image/*{ext}"))]


def run_case(ds, c):
    f = f"{OUT}/{c}.json"
    if os.path.exists(f): return
    from judge_with_reference import judge_with_reference_accept as J
    d, ext = SRC[ds]; img = tifffile.imread(f"{REPO}/{d}/image/{c}{ext}")
    files = sorted(glob.glob(f"{REPO}/{d}/segmentations/{c}_pred_*.tif")); ms = [tifffile.imread(x) > 0 for x in files]
    t0 = time.time(); out = J(img, ms, ds); sec = time.time() - t0
    g = f"{REPO}/{d}/sample_groundtruth/{c}_gt{ext}"; real = None
    if os.path.exists(g):
        gt = tifffile.imread(g) > 0; real = [float(2 * (m & gt).sum() / (m.sum() + gt.sum())) for m in ms]
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(ds=ds, case=c, files=[os.path.basename(x) for x in files], scores=[r["rank_score"] for r in out["masks"]], quality=[r["quality"] for r in out["masks"]],
                   verdict=out["verdict"], why=out["why"], real=real, seconds=sec), open(f, "w"))
    print(c, out["verdict"]["balanced"], f"{sec:.0f}s", flush=True)


def report():
    import pandas as pd
    from scipy.stats import spearmanr
    R = [json.load(open(f)) for f in sorted(glob.glob(f"{OUT}/*.json"))]
    out = [f"# All given 3D volumes through the judge the app ships ({len(R)} volumes, all masks, full size)", ""]
    for ds in ["vesicle", "placenta"]:
        V = [r for r in R if r["ds"] == ds]
        csv = pd.read_csv(f"{REPO}/workspaces/will/submission-3d/{ds}_ranking_draft.csv")["file"].tolist()
        out += [f"## {ds}: {len(V)} volumes", "", "| mode | accept | review | reject |", "|---|---|---|---|"]
        for m in ("cautious", "balanced", "lenient"):
            v = [r["verdict"][m] for r in V]; out.append(f"| {m} | {v.count('accept')} | {v.count('review')} | {v.count('reject')} |")
        same, rho = 0, []
        for r in V:
            mine = [r["files"][i] for i in np.argsort(-np.array(r["scores"]), kind="stable")]; theirs = [x for x in csv if x in set(r["files"])]
            same += mine[0] == theirs[0]
            rho.append(spearmanr([mine.index(x) for x in r["files"]], [theirs.index(x) for x in r["files"]])[0])
        out += ["", f"- Same first mask as the draft CSV in {same} of {len(V)} volumes; order agreement (Spearman) median {np.nanmedian(rho):.3f}, lowest {np.nanmin(rho):.3f}"
                f" ({[r['case'] for r, x in zip(V, rho) if x < .99]} below 0.99)."]
        L = [r for r in V if r["real"]]
        for r in L:
            top = int(np.argmax(r["scores"])); out.append(f"- labelled {r['case']}: {r['verdict']['balanced']}; first mask real Dice {r['real'][top]:.3f} (best {max(r['real']):.3f}, worst {min(r['real']):.3f})")
        out.append(f"- Seconds per volume: median {np.median([r['seconds'] for r in V]):.0f}, max {max(r['seconds'] for r in V):.0f}")
        rv = [r['case'] for r in V if r['verdict']['balanced'] != 'accept']; out += [f"- Not accepted (balanced): {rv}", ""]
    out += ["For comparison, E19 (analysis script, agreement measured the same way): top bad in 0 of 58 loop/sealed volumes with all masks; floors vesicles 0.748, placenta 0.792."]
    txt = "\n".join(out); open(os.path.join(HERE, "report_e26.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        V = vols()
        if len(sys.argv) > 2: k, n = map(int, sys.argv[2].split("/")); V = V[k::n]
        for ds, c in V: run_case(ds, c)
    else: report()
