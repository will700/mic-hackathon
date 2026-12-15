# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "tifffile", "imagecodecs", "pillow", "scikit-image"]
# ///
"""Lamella (FIB-SEM) dataset -> small browser files.  uv run prep/fibsem.py [--force]

Per image: a 768 px picture, the four candidate label maps stacked A..D in one grey PNG (class number x 50),
a thumbnail, and the numbers the view shows. Dataset level: how often simple rules find the proofread label
without the key.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from common import RAW, out_dir, write_index

import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import tifffile
from PIL import Image
from skimage import filters, measure

DS = "fibsem"
SLOTS = "ABCD"
W, H = 768, 512          # half the raw 1536 x 1024
NCLS = 5                 # 0 background, 1 GIS, 2 lamella, 3 cracks and holes, 4 vacuum
LABEL_SCALE = 50         # class c is stored as grey c*50, so the browser can round away any colour handling
SPECK = 64               # a labelled region smaller than this many raw pixels counts as a speck
HERO_COLORS = {1: (245, 166, 35), 2: (46, 158, 79), 3: (229, 56, 59), 4: (242, 210, 27)}  # as in web/lib.js


def agreement(a, b):
    """(mean IoU over the classes present in either map, fraction of pixels that agree, IoU per class or None)."""
    m = np.bincount(a.ravel().astype(np.int64) * NCLS + b.ravel(), minlength=NCLS * NCLS).reshape(NCLS, NCLS)
    inter = np.diag(m)
    union = m.sum(0) + m.sum(1) - inter
    iou = [float(i / u) if u else None for i, u in zip(inter, union)]
    present = [x for x in iou if x is not None]
    return sum(present) / len(present), float(inter.sum() / m.sum()), iou


def boundaries(lab):
    """True where a pixel's class differs from its right or lower neighbour."""
    b = np.zeros(lab.shape, bool)
    b[:, :-1] |= lab[:, :-1] != lab[:, 1:]
    b[:-1] |= lab[:-1] != lab[1:]
    return b


def r6(x):
    # six decimals: the candidates differ in the fourth, so coarser rounding would invent ties
    return None if x is None else round(float(x), 6)


def process(job):
    cid, batch, image_rel, label_rels, key, force = job
    out = out_dir(DS)
    meta_path = out / "cases" / f"{cid}.json"
    if meta_path.exists() and not force:
        return json.loads(meta_path.read_text())

    raw = RAW[DS]
    with tifffile.TiffFile(raw / image_rel) as tf:
        img = tf.asarray()
        try:
            px_nm = json.loads(tf.pages[0].description)["pixel_size"]["x"] * 1e9
        except Exception:
            px_nm = None
    bits = img.dtype.itemsize * 8
    lo, hi = np.percentile(img, (0.5, 99.5))   # 8 and 16 bit files alike: clip the extreme 0.5 % at each end
    img8 = (np.clip((img.astype(np.float32) - lo) / max(hi - lo, 1e-6), 0, 1) * 255).astype(np.uint8)
    labs = {s: tifffile.imread(raw / label_rels[s]) for s in SLOTS}
    for s, lab in labs.items():
        assert lab.shape == img.shape and lab.max() < NCLS, (cid, s, lab.shape, int(lab.max()))

    # pictures
    pic = Image.fromarray(img8)
    # quality 60: the pictures are mostly detector noise, which does not compress; this keeps one near 80 kB for a phone
    pic.resize((W, H), Image.LANCZOS).save(out / "images" / f"{cid}.webp", quality=60, method=6)
    pic.resize((96, 64), Image.LANCZOS).save(out / "thumbs" / f"{cid}.webp", quality=70)
    small = [np.asarray(Image.fromarray(labs[s]).resize((W, H), Image.NEAREST)) for s in SLOTS]
    Image.fromarray(np.vstack(small) * LABEL_SCALE).save(out / "labels" / f"{cid}.png", optimize=True)

    # picture-based signals
    x = img8.astype(np.float32)
    grad = filters.sobel(filters.gaussian(x, sigma=2))  # sigma 2 px forgives a boundary that is a pixel or two off
    grad_mean = float(grad.mean()) or 1.0
    n = x.size
    var_total = float(x.var()) * n or 1.0

    truth = next(s for s in SLOTS if key[s] == "proofread")
    slots = {}
    for s in SLOTS:
        lab = labs[s]
        flat = lab.ravel()
        cnt = np.bincount(flat, minlength=NCLS)
        sums = np.bincount(flat, weights=x.ravel(), minlength=NCLS)
        sq = np.bincount(flat, weights=(x * x).ravel(), minlength=NCLS)
        within = float(np.sum((sq - sums**2 / np.maximum(cnt, 1))[cnt > 0]))
        b = boundaries(lab)
        regions = measure.regionprops(measure.label(lab, background=0, connectivity=2))
        by_class = [int(lab[tuple(r.coords[0])]) for r in regions]
        slots[s] = {
            "who": key[s],
            "cover": [r6(c / n) for c in cnt],
            "lamella_regions": by_class.count(2),
            "crack_regions": by_class.count(3),
            "specks": sum(1 for r in regions if r.area < SPECK),
            # mean picture gradient under the label boundaries, relative to the picture's mean gradient (1 = chance)
            "edge": r6(grad[b].mean() / grad_mean) if b.any() else None,
            # share of the picture's grey-level variance explained by "one grey level per class" (0..1)
            "uniform": r6(1 - within / var_total),
            "boundary": r6(b.mean()),
        }

    iou = [[1.0] * 4 for _ in SLOTS]
    px = [[1.0] * 4 for _ in SLOTS]
    for i in range(4):
        for j in range(i + 1, 4):
            m, p, per = agreement(labs[SLOTS[i]], labs[SLOTS[j]])
            iou[i][j] = iou[j][i] = r6(m)
            px[i][j] = px[j][i] = r6(p)
            for a, c in ((i, j), (j, i)):
                if SLOTS[c] == truth:
                    slots[SLOTS[a]]["vs_truth"] = {"miou": r6(m), "px": r6(p), "class_iou": [r6(v) for v in per]}
    slots[truth]["vs_truth"] = {"miou": 1.0, "px": 1.0, "class_iou": None}
    for i, s in enumerate(SLOTS):
        slots[s]["agree"] = r6(sum(iou[i][j] for j in range(4) if j != i) / 3)
        slots[s]["agree_px"] = r6(sum(px[i][j] for j in range(4) if j != i) / 3)

    case = {
        "id": cid, "batch": batch, "bits": bits, "px_nm": r6(px_nm),
        "thumb": f"thumbs/{cid}.webp", "image": f"images/{cid}.webp", "labels": f"labels/{cid}.png",
        "truth": truth, "slots": slots, "iou": iou, "px": px,
    }
    meta_path.write_text(json.dumps(case, separators=(",", ":")))
    return case


def hit_rate(cases, value, sign=1):
    """Share of images where the slot with the highest sign*value is the proofread one. Ties split the credit."""
    hits = 0.0
    for c in cases:
        v = [value(c["slots"][s]) for s in SLOTS]
        v = [-np.inf if q is None else sign * q for q in v]
        best = [s for s, q in zip(SLOTS, v) if q == max(v)]
        hits += (c["truth"] in best) / len(best)
    return hits / len(cases)


def write_hero(out, case):
    """One representative picture: the image with its proofread label laid over it."""
    pic = np.asarray(Image.open(out / case["image"]).convert("RGB")).astype(np.float32)
    lab = np.asarray(Image.open(out / case["labels"]))[SLOTS.index(case["truth"]) * H:][:H] // LABEL_SCALE
    for c, rgb in HERO_COLORS.items():
        pic[lab == c] = 0.6 * pic[lab == c] + 0.4 * np.array(rgb, np.float32)
    Image.fromarray(pic.astype(np.uint8)).save(out / "hero.webp", quality=85)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="rebuild files that already exist")
    args = ap.parse_args()

    # self-check: a map agrees fully with itself, and two maps that share half their pixels score a third on overlap
    rows, cols = np.array([[1, 1], [2, 2]], np.uint8), np.array([[1, 2], [1, 2]], np.uint8)
    assert agreement(rows, rows)[:2] == (1.0, 1.0) and agreement(rows, cols)[:2] == (1 / 3, 0.5)

    raw, out = RAW[DS], out_dir(DS)
    for sub in ("images", "thumbs", "labels", "cases"):
        (out / sub).mkdir(exist_ok=True)
    key = {r["image_id"]: r for r in csv.DictReader(open(raw / "key.csv"))}
    jobs = []
    for r in csv.DictReader(open(raw / "data.csv")):
        batch = next(p for p in pathlib.PurePosixPath(r["image"]).parts if p.startswith("batch_"))
        jobs.append((r["image_id"], batch, r["image"], {s: r[f"label_{s}"] for s in SLOTS}, key[r["image_id"]], args.force))

    cases = []
    with ProcessPoolExecutor() as pool:
        for i, case in enumerate(pool.map(process, jobs), 1):
            cases.append(case)
            if i % 20 == 0 or i == len(jobs):
                print(f"  {i}/{len(jobs)} images", flush=True)

    hero = next((c for c in cases if c["id"] == "img_0152"), cases[0])  # the frame in the organisers' screenshot
    write_hero(out, hero)

    # (id, name, what it does, value per candidate, sign, chosen after looking at the key?)
    rules = [
        ("consensus", "Most agreement (mean IoU)", "Pick the candidate that overlaps most with the other three, averaged over classes.", lambda s: s["agree"], 1, False),
        ("consensus_px", "Most agreement (pixels)", "Pick the candidate that shares the most pixels with the other three.", lambda s: s["agree_px"], 1, False),
        ("outlier", "Least agreement (mean IoU)", "Pick the candidate that overlaps least with the other three.", lambda s: s["agree"], -1, False),
        ("edge", "Boundaries on edges", "Pick the candidate whose class boundaries sit on the strongest edges of the picture.", lambda s: s["edge"], 1, False),
        ("uniform", "Even grey inside classes", "Pick the candidate whose classes are each most uniform in grey level.", lambda s: s["uniform"], 1, False),
        # The two below use the label alone. They were chosen after looking at the key, so treat them as leads to test.
        ("specks", "Fewest specks", f"Pick the candidate with the fewest labelled regions under {SPECK} pixels. Chosen after looking at the key.", lambda s: s["specks"], -1, True),
        ("vacuum", "Least vacuum", "Pick the candidate that labels the smallest area as vacuum. Chosen after looking at the key.", lambda s: s["cover"][4], -1, True),
    ]
    n = len(cases)
    rule_rows = [{"id": i, "name": name, "how": how, "rate": r6(hit_rate(cases, f, sign)), "after_key": after}
                 for i, name, how, f, sign, after in rules]
    by_slot = {s: sum(c["truth"] == s for c in cases) for s in SLOTS}
    top = max(by_slot, key=by_slot.get)
    rule_rows.append({"id": "slot", "name": f"Always slot {top}", "after_key": True, "rate": r6(by_slot[top] / n),
                      "how": f"Read off the key: slot {top} holds the proofread label in {by_slot[top]} of {n} images, where an even shuffle "
                             f"would give about {n / 4:.0f}. Not knowable without the key, and the hidden test set may be shuffled differently."})
    rule_rows.append({"id": "random", "name": "Blind guess", "how": "Pick one of the four at random.", "rate": 0.25, "after_key": False})

    models = {}
    for who in ("model_1", "model_2", "model_3"):
        got = [s["vs_truth"] for c in cases for s in c["slots"].values() if s["who"] == who]
        models[who] = {
            "miou": r6(np.mean([g["miou"] for g in got])),
            "px": r6(np.mean([g["px"] for g in got])),
            "class_iou": [r6(np.mean(v)) if (v := [g["class_iou"][k] for g in got if g["class_iou"][k] is not None]) else None for k in range(NCLS)],
            "identical_to_truth": sum(g["px"] == 1 for g in got),
        }

    # Does agreement with the other three track the true score? Models only: the proofread label scores 1 by definition.
    pts = [(s["agree"], s["vs_truth"]["miou"]) for c in cases for s in c["slots"].values() if s["who"] != "proofread"]
    best_hits = 0
    for c in cases:
        ms = [s for s in c["slots"].values() if s["who"] != "proofread"]
        best_hits += max(ms, key=lambda s: s["agree"]) is max(ms, key=lambda s: s["vs_truth"]["miou"])
    consensus = {"r": r6(np.corrcoef(*zip(*pts))[0, 1]), "best_model_hits": best_hits}

    write_index(DS, {
        "title": "Lamella milling (FIB-SEM)",
        "summary": {
            "cases": n, "candidates_per_case": 4, "with_truth": n,
            "what": "Electron microscope pictures of a thin slice of frozen cell being milled, each with four candidate outlines of its parts; one of the four was corrected by a person and the task is to tell which.",
            "hero": "hero.webp",
        },
        "size": [W, H], "label_scale": LABEL_SCALE, "slots": list(SLOTS),
        "classes": ["Background", "Platinum layer (GIS)", "Lamella", "Cracks and holes", "Vacuum"],
        "rules": rule_rows, "models": models, "truth_by_slot": by_slot, "consensus": consensus,
        "cases": cases,
    })
    for row in rule_rows:
        print(f"  {row['name']:<28} {100 * row['rate']:5.1f}%")
    for who, m in models.items():
        print(f"  {who}: mean IoU {m['miou']:.3f}, pixel agreement {m['px']:.3f}, identical to proofread in {m['identical_to_truth']}")
    print(f"  agreement vs true score, models only: r = {consensus['r']:.2f}; most-agreeing model is the best one in {best_hits}/{n}")
    size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file()) / 1e6
    print(f"wrote {n} cases to {out.name}/ ({size:.0f} MB)")


if __name__ == "__main__":
    main()
