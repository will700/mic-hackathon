# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "scikit-image", "scikit-learn"]
# ///
"""DRAFT 3D submission: rank the given masks inside every vesicle and placenta volume with Judge v6, best first.

usage: uv run make_csv.py [WORKERS]   -> placenta_ranking_draft.csv, vesicle_ranking_draft.csv (one column, header `file`, grouped by volume)
Per-volume scores are cached in data/_work/submission-3d/scores_v6/<volume>.json, with two label-free cross-checks for test_csv.py
(median overlap with the other masks; overlap with "at least 3 of the others"). Nothing here reads a true label.
Format as we read the organisers' text (docs/notes/2026-12-15-challenge-1.8-brief-and-data.md); still to be confirmed by them.
"""
import csv, glob, json, os, re, sys
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../..")); W = f"{REPO}/data/_work/submission-3d/scores_v6"
DS = {"placenta": (f"{REPO}/data/placenta/Hackathon", "WL"), "vesicle": (f"{REPO}/data/cryoet/CryoET_Synaptic_Vesicle", "CryoET")}


def volumes(ds):
    root, _ = DS[ds]; return sorted(os.path.basename(p).split(".")[0] for p in glob.glob(f"{root}/image/*.tif*"))


def files(ds, c):
    return sorted(glob.glob(f"{DS[ds][0]}/segmentations/{c}_pred_*.tif*"))


def run(a):
    ds, c = a; out = f"{W}/{c}.json"
    if os.path.exists(out): return c
    import tifffile
    sys.path.insert(0, os.path.join(REPO, "workspaces/yoel/judge-audit")); from judge_v6 import judge_v6_no_models
    f = files(ds, c); img = tifffile.imread(glob.glob(f"{DS[ds][0]}/image/{c}.tif*")[0]); M = [tifffile.imread(x) for x in f]
    j = judge_v6_no_models(img, M, ds); B = [m > 0 for m in M]; n = len(B)
    dice = lambda a, b: float(2 * (a & b).sum() / max(a.sum() + b.sum(), 1)); vote = np.sum(B, 0, dtype=np.uint8)
    D = np.array([[dice(B[i], B[k]) if i != k else np.nan for k in range(n)] for i in range(n)])
    r = dict(volume=c, dataset=ds, judge_version="v6", files=[os.path.basename(x) for x in f], judge=[float(m["rank_score"]) for m in j["masks"]],
             median=[float(np.nanmedian(D[i])) for i in range(n)], vote3=[dice(B[i], (vote - B[i]) >= min(3, n // 2)) for i in range(n)],
             size=[float(b.mean()) for b in B])
    json.dump(r, open(out + ".tmp", "w")); os.replace(out + ".tmp", out); return c


if __name__ == "__main__":
    os.makedirs(W, exist_ok=True); jobs = [(ds, c) for ds in DS for c in volumes(ds)]
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as p:
        for c in p.imap_unordered(run, jobs): print(c, flush=True)
    for ds in DS:
        with open(f"{HERE}/{ds}_ranking_draft.csv", "w", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n"); w.writerow(["file"])
            for c in volumes(ds):
                r = json.load(open(f"{W}/{c}.json"))
                for i in sorted(range(len(r["files"])), key=lambda i: (-r["judge"][i], -r["vote3"][i], r["files"][i])): w.writerow([r["files"][i]])
        print("wrote", f"{ds}_ranking_draft.csv")
