# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "tifffile", "imagecodecs", "mrcfile>=1.5", "pillow", "scipy", "scikit-image"]
# ///
"""The loop of shared/app/loop for one short clip, with img_0146 at full size as the image a person looks at. Started by clip.mjs.
When the person has accepted, it says how many pixels were wrong before and after, against the mask a person corrected. The app never sees that one."""
import csv, json, os, pathlib, sys, tempfile, time

os.environ["MASKCHECK_DEV"] = "1"  # never one of the 37 held-back images, and never the corrected mask
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "shared/app/loop"))
import run
import tifffile

CASE, DATA = "img_0146", ROOT / "data/fibsem"
WAIT = [CASE, *run.SCENE]  # the tool would ask about CASE first, too


def files():
    """{model_1..3, proofread, image: path} of CASE"""
    key, row = ({r["image_id"]: r for r in csv.DictReader(open(DATA / f))}[CASE] for f in ("key.csv", "data.csv"))
    return {"image": DATA / row["image"], **{key[s]: DATA / row[f"label_{s}"] for s in "ABCD"}}


def main(port, slow):
    split, f = json.load(open(ROOT / "shared/splits/lamella_split.json")), files()
    assert CASE in split["dev"] and not set(WAIT) & set(split["holdout"])
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        os.environ["XDG_CONFIG_HOME"] = str(t / "settings")
        for to, name in [("images", "image"), *((f"masks/model_{k}", f"model_{k}") for k in (1, 2, 3))]:
            (t / to).mkdir(parents=True)
            (t / to / f"{CASE}.tif").symlink_to(f[name].resolve())
        home = run.home
        run.home = lambda case: t if case == CASE else home(case)
        run.ORDER, run.PACE, run.QUICK, run.WORK, run.SLOW = [*WAIT, "img_0004"], .3, .3, .1, slow
        s, bound = run.start(port)
        print("ready", flush=True)
        at = bound.loop.app.store
        while True:
            time.sleep(1)
            new = at.path and next(iter(at.path.glob(f"corrected/*/{CASE}.tif")), None)
            if new:
                truth, old = tifffile.imread(f["proofread"]), tifffile.imread(f[new.parent.name])
                print(f"{new.parent.name}: {(old != truth).sum()} wrong pixels before, {(tifffile.imread(new) != truth).sum()} after, of {truth.size}", file=sys.stderr, flush=True)
                break
        while True:
            time.sleep(1)


if __name__ == "__main__":  # the judge starts this file again in its own processes
    main(int(sys.argv[1]), float(sys.argv[2]))
