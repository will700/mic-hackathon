# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "pandas", "tifffile", "imagecodecs", "pillow", "scikit-learn", "scikit-image"]
# ///
"""What are the places judge version 5 would ask an expert about, and how many are real mistakes?
The app's own code finds the places (no limit of 6 here), the true label only checks them. Nothing is tuned and no order is chosen.
Lamella: 132 dev images, once with the 3 model masks (what the app sees) and once with all 4 given masks. 3D: the 7 labelled volumes.
Run from the repo root: uv run workspaces/yoel/review-order/places.py   (then facts.py)"""
import csv, json, os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from scipy import ndimage as ndi
os.environ.setdefault("OMP_NUM_THREADS", "1")
R = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "shared/app"), str(R / "workspaces/will/overnight/judge")]
from mask_inbox import OBJECTS, readers
from mask_inbox.judging import DEEP, FLAT, LEAST, SLICES, SUSPECT, shrink
from overnight_judge import overnight_judge

SETS = {"lamella": R / "data/fibsem", "vesicle": R / "data/cryoet", "placenta": R / "data/placenta"}

def one(job):
    object, setup, id, path, masks, truth = job
    img, spacing = readers.image(path)
    names = OBJECTS[object]["classes"]
    ms = [readers.mask(p, s, img.shape, names) for s, p in masks]
    t = readers.mask(truth, "truth", img.shape, names)
    said = overnight_judge(img, ms, object, spacing)
    cube = lambda a: a if img.ndim == 3 else a[None]
    Z, Y, X = cube(img).shape
    fz, f = -(-Z // SLICES), max(1, -(-max(Y, X) // (DEEP if img.ndim == 3 else FLAT)))
    how = "any" if OBJECTS[object].get("thin") else "most"
    best = int(np.argmax([m["rank_score"] for m in said["masks"]]))
    places, cases = [], []
    for i, (src, _) in enumerate(masks):
        mp = cube(np.asarray(said["masks"][i]["map"])); raw = mp >= SUSPECT
        wrong = cube(ms[i] != t)
        small = shrink(raw, fz, f, how).astype(bool)
        lab, n = ndi.label(small, np.ones((3, 3, 3)))
        up = lab.repeat(fz, 0).repeat(f, 1).repeat(f, 2)[:Z, :Y, :X]
        at = up[raw]; cnt = lambda w=None: np.bincount(at, w, n + 1)[1:]
        size, px, bad, sure = np.bincount(lab.ravel(), minlength=n + 1)[1:], cnt(), cnt(wrong[raw].astype(float)), cnt(mp[raw].astype(float))
        keep = np.flatnonzero(size >= LEAST)
        key = dict(object=object, setup=setup, case=id, mask=src, best=i == best)
        for k in keep:
            places.append({**key, "size": size[k], "raw": px[k], "wrong": bad[k], "sure": sure[k] / max(px[k], 1)})
        cases.append({**key, "pixels": wrong.size, "wrong": int(wrong.sum()), "marked": int(raw.sum()), "marked_wrong": int((raw & wrong).sum()), "places": len(keep),
                      "quality": said["masks"][i]["quality"], "verdict": said["verdict"]["balanced"], "levels": len(np.unique(mp))})
    return places, cases

def jobs():
    d = next(p.parent for p in SETS["lamella"].rglob("key.csv") if "__MACOSX" not in p.parts)
    dev = set(json.loads((R / "shared/splits/lamella_split.json").read_text())["dev"])
    who = {r["image_id"]: r for r in csv.DictReader(open(d / "key.csv"))}
    for r in csv.DictReader(open(d / "data.csv")):
        id = r["image_id"]
        if id not in dev: continue
        m = [(who[id][s], d / r[f"label_{s}"]) for s in "ABCD"]
        m = [m[k] for k in np.random.default_rng(int(id[4:])).permutation(4)]  # slots shuffled, as our rules ask
        t = next(p for s, p in m if s == "proofread")
        yield "lamella", "3 model masks", id, d / r["image"], [x for x in m if x[0] != "proofread"], t
        yield "lamella", "4 given masks", id, d / r["image"], m, t
    for o in ("vesicle", "placenta"):
        for c in readers.scan(SETS[o])["cases"]:
            t = next(iter(next(x for x in SETS[o].iterdir() if x.is_dir()).glob(f"sample_groundtruth/{c['id']}_gt.*")), None)
            if t: yield o, "all given masks", c["id"], c["image"], c["masks"], t

if __name__ == "__main__":
    J = list(jobs()); print(len(J), "runs")
    with ProcessPoolExecutor(6) as ex: out = list(ex.map(one, J))
    here = R / "data/_work/review_order"; here.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([p for a, _ in out for p in a]).to_csv(here / "places.csv", index=False, float_format="%.4g")
    pd.DataFrame([c for _, b in out for c in b]).to_csv(here / "masks.csv", index=False, float_format="%.6g")
