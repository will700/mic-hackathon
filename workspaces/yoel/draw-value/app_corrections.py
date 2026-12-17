# /// script
# dependencies = ["numpy", "tifffile", "imagecodecs", "pillow", "scipy", "scikit-image"]
# ///
"""Does the app's own correction make real masks better? A perfect expert answers every place the app marks in its best mask.

    MASKCHECK_DEV=1 uv run shared/app/run.py run data/fibsem --object lamella --results <folder>
    uv run workspaces/yoel/draw-value/app_corrections.py <folder>

Dev images only. The human-corrected mask stands in for the truth, and is opened here, never by the app.
"""
import csv, json, os, pathlib, shutil, sys, tempfile
import numpy as np, tifffile
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "shared/app")); os.environ["MASKCHECK_DEV"] = "1"  # the dev images and the three models, or the app opens all 169 images
from mask_inbox import correct, readers
from mask_inbox.results import Store

at = pathlib.Path(tempfile.mkdtemp()) / "r"; shutil.copytree(sys.argv[1], at); (at / "answers.jsonl").unlink(missing_ok=True)
data = next(p.parent for p in (ROOT / "data/fibsem").rglob("key.csv"))
who = {r["image_id"]: next(s for s in "ABCD" if r[s] == "proofread") for r in csv.DictReader(open(data / "key.csv"))}
truth = {r["image_id"]: data / r[f"label_{who[r['image_id']]}"] for r in csv.DictReader(open(data / "data.csv"))}
dev = set(json.loads((ROOT / "shared/splits/lamella_split.json").read_text())["dev"])
s, files, rows = Store(at), {c["id"]: dict(c["masks"]) for c in readers.scan(ROOT / "data/fibsem")["cases"]}, []
for id, c in s.cases.items():
    assert id in dev, f"{id} is no dev image. Make the results with MASKCHECK_DEV=1"
    j = c["order"][0]
    if not c["masks"][j]["flags"]:
        continue
    t, page, f = tifffile.imread(truth[id]), correct.small(s, c)[j], c["step"][0]
    base = {"kind": "answer", "case": id, "files": c["files"], "judge": c["judge"], "mask": j + 1}
    s.say([{**base, "place": i + 1, "says": int(np.bincount(t[::f, ::f][: page.shape[0], : page.shape[1]][(page >> 4 & 7) == i + 1]).argmax())} for i in range(len(c["masks"][j]["flags"]))])
    todo, key = correct.fixes(c, s.said(id)[id], j)
    old = tifffile.imread(files[id][c["masks"][j]["source"]])
    new = tifffile.imread(at / correct.write(s, c, j, key)["file"]) if todo else old
    rows.append((id, len(c["masks"][j]["flags"]), len(todo), int((old != t).sum()), int((new != t).sum())))
shutil.rmtree(at.parent)
a = np.array([r[1:] for r in rows]); ch = a[:, 1] > 0
print(f"{len(rows)} images with places, {a[:, 0].sum()} answers. {ch.sum()} masks corrected: {(a[ch, 3] < a[ch, 2]).sum()} better, {(a[ch, 3] > a[ch, 2]).sum()} worse")
print(f"Wrong pixels in the corrected masks: {a[ch, 2].sum()} before, {a[ch, 3].sum()} after ({100 * (1 - a[ch, 3].sum() / a[ch, 2].sum()):.0f}% fewer). In the middle image {100 * np.median(1 - a[ch, 3] / a[ch, 2]):.0f}% fewer")
worst = sorted(((r[4] - r[3], r[0]) for r in rows if r[2]), reverse=True)[:3]; print("Most harmed (pixels, of 1.6 million):", worst)
