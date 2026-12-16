# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["numpy", "tifffile", "imagecodecs", "mrcfile>=1.5", "pillow", "scipy", "scikit-image", "onnxruntime"]
# ///
"""What is the error map worth when there is only ONE mask for an image? The map of the app itself, as the page draws it, against the right answer.
Each given mask goes through the app's own code alone, as if a lab had one model. Dev images and labelled volumes only.

    uv run workspaces/yoel/one-mask/measure.py OBJECT WITH [JUDGE] [IMAGES]      writes data/_work/one-mask/csv/OBJECT-WITH-JUDGE.csv, one row for each mask
    OBJECT  lamella, vesicle or placenta
    WITH    none     without the model files, as after the normal install
            shipped  with the files of the release. Fair for volumes (they never saw the labelled ones). For lamella they learned from these same images
            folds    lamella: five models by the same recipe (train_folds.py), each used only on the milling sequences it never saw
    JUDGE   v6 (workspaces/yoel/judge-audit/judge_v6.py, the team's judge since 16 Dec) or v5 (the one before it)"""
import csv, gzip, json, os, pathlib, re, sys, time
import numpy as np, tifffile
R = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "shared/app"))
OBJECT, WITH, JUDGE, SOME = sys.argv[1], sys.argv[2], (sys.argv[3:] or ["v6"])[0], int(sys.argv[4]) if len(sys.argv) > 4 else None
OUT = R / "data/_work/one-mask"; OUT.mkdir(parents=True, exist_ok=True)
EMPTY = OUT / "no-files"; EMPTY.mkdir(exist_ok=True)
folder = lambda fold: {"none": EMPTY, "shipped": R / "data/_work/judge-weights", "folds": OUT / f"fold{fold}"}[WITH]
os.environ["MASKCHECK_MODELS"] = str(folder(0))
from mask_inbox import judging, kinds, readers
from mask_inbox.judge import built_in_judge, cuts, models
split = json.loads((R / "shared/splits/lamella_split.json").read_text()); FOLD = {i: int(f.split("_")[1]) for f, l in split["dev_folds"].items() for i in l}

kept, home, name = {}, models, "reference"
if JUDGE == "v6":
    sys.path.insert(0, str(R / "workspaces/yoel/judge-audit")); import judge_v6
    built_in_judge, home, name = judge_v6.judge_v6, judge_v6, "_reference_probs"
reference = getattr(home, name)
def once(image, object):  # the reference depends on the image only, so it is drawn once for all masks of an image
    if not kept: kept[0] = reference(image, object)
    return kept[0]
setattr(home, name, once)


def cases():
    if OBJECT == "lamella":
        d = next(p.parent for p in (R / "data/fibsem").resolve().rglob("key.csv") if "__MACOSX" not in p.parts)
        who = {r["image_id"]: r for r in csv.DictReader(open(d / "key.csv"))}
        for r in csv.DictReader(open(d / "data.csv")):
            if r["image_id"] in FOLD:
                assert r["image_id"] not in split["holdout"]
                slot = {who[r["image_id"]][s]: d / r[f"label_{s}"] for s in "ABCD"}
                yield r["image_id"], d / r["image"], slot.pop("proofread"), sorted(slot.items())
    else:
        d = next((R / {"vesicle": "data/cryoet", "placenta": "data/placenta"}[OBJECT]).resolve().rglob("sample_groundtruth"))
        for gt in sorted(d.glob("*_gt.tif*")):
            id = re.sub("_gt$", "", gt.stem); image = next((d.parent / "image").glob(f"{id}.tif*"))
            yield id, image, gt, sorted((f.stem.split("_pred_")[1], f) for f in (d.parent / "segmentations").glob(f"{id}_pred_*.tif*"))


kind = {**kinds.kind(OBJECT), "deep": judging.OBJECTS[OBJECT]["deep"]}; rows, began = [], time.time()
for n, (id, image, truth, masks) in enumerate(list(cases())[:SOME]):
    kept.clear()
    if WITH == "folds": os.environ["MASKCHECK_MODELS"] = str(folder(FOLD[id])); models._net.cache_clear()
    assert bool(models.file(OBJECT)) == (WITH != "none"), "the model files are not what this run is about"
    right = tifffile.imread(truth); right = (right > 0).astype(np.uint8) if OBJECT != "lamella" else right.astype(np.uint8)
    for source, file in masks:
        entry = {"masks": [], "order": []}; t = time.time()
        pictures = judging.judge_files({"id": id, "image": image, "masks": [(source, file)], "files": ""}, kind, built_in_judge, lambda *a: None, entry); took = time.time() - t
        (W, H), D, (f, fz) = entry["size"], entry["slices"], entry["step"]
        page = np.frombuffer(gzip.decompress(pictures["masks.gz"]), "<u2").reshape(D, H, W); level, place, says = page >> 10, page >> 4 & 63, page & 15
        real = judging.shrink(right.reshape(-1, *right.shape[-2:]), fz, f, "any" if kind["thin"] else "most").reshape(D, H, W)
        wrong, red = says != real, level > 0; flags = entry["masks"][0]["flags"]; thing = says > 0
        hits = [float(wrong[place == i + 1].mean()) for i in range(min(6, len(flags)))]
        # red in the middle of things and not at their borders: only a place that a border cannot explain helps somebody
        rows.append(dict(image=id, source=source, red=red.mean(), red_of_thing=red[thing].mean(), solid=(level > 31).mean(), wrong=wrong.mean(), right_red=wrong[red].mean() if red.any() else "", found=red[wrong].mean() if wrong.any() else "",
                         places=len(flags), **{f"place{k + 1}": hits[k] if k < len(hits) else "" for k in range(6)}, seconds=round(took, 2)))
    print(n + 1, id, f"{time.time() - began:.0f} s", flush=True)
(OUT / "csv").mkdir(exist_ok=True)
with open(OUT / f"csv/{OBJECT}-{WITH}-{JUDGE}.csv", "w", newline="") as f:
    w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
