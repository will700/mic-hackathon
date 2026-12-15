# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "tifffile", "imagecodecs", "pillow", "scipy"]
# ///
"""Teaching pictures for the Learn tab -> data/_web/learn/.  uv run prep/learn.py [--force] [--check]

A handful of small WebP pictures cut from the raw data, each one a real case, plus index.json with the numbers the
lessons quote that no other prep script computes (how connected the placenta masks are). Under 3 MB in total.
A dataset that is not on disk is skipped; the Learn tab then shows "picture not prepared" for its pictures.

  lamella.webp, lamella-labels.webp       one whole picture, plain and with the proofread label coloured in
  shared-picture / -proofread / -models   a crop where all three models make the same mistake (circled)
  vesicle.webp, -truth, -candidate        a crop of one tomogram slice: plain, the true mask, a candidate that leaves parts out
  placenta.webp, placenta-truth.webp      one slice of one volume, plain and with the true mask
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from common import RAW, out_dir, write_index

import argparse
import csv
import json

import numpy as np
import tifffile
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

DS = "learn"
TRUTH = (47, 107, 255)       # --truth in web/styles.css: only ever the known answer
CANDIDATE = (232, 89, 12)    # CANDIDATE[0] in web/lib.js
CLASS = {1: (245, 166, 35), 2: (46, 158, 79), 3: (229, 56, 59), 4: (242, 210, 27)}   # LAMELLA_CLASSES in web/lib.js
LAMELLA_WHOLE = "img_0015"   # has all five classes, cracks included
LAMELLA_SHARED = "img_0127"  # the person marked a crack; all three models call it vacuum
VESICLE = "008"              # a tomogram with the true answer
PLACENTA = ["WL019", "WL011"]  # the two volumes with the true answer; the first one is pictured


def grey8(a, lo=0.5, hi=99.5):
    """Stretch a float or 16 bit picture to 0..255 between two percentiles."""
    a = a.astype(np.float32)
    p, q = np.percentile(a, (lo, hi))
    return (np.clip((a - p) / max(q - p, 1e-9), 0, 1) * 255).astype(np.uint8)


def tint(grey, mask, colour, alpha=0.45):
    """Grey picture -> RGB with the masked pixels tinted."""
    rgb = np.stack([grey] * 3, -1).astype(np.float32)
    rgb[mask] = (1 - alpha) * rgb[mask] + alpha * np.array(colour, np.float32)
    return rgb.astype(np.uint8)


def save(arr, name, size=None, quality=80):
    im = Image.fromarray(arr)
    if size:
        im = im.resize(size, Image.LANCZOS)
    im.save(out_dir(DS) / name, quality=quality, method=6)
    return name


def window(mask, h, w):
    """Top-left corner of the h x w window holding the most marked pixels."""
    s = ndi.uniform_filter(mask.astype(np.float32), (h, w), mode="constant")
    cy, cx = np.unravel_index(s.argmax(), s.shape)
    return (int(np.clip(cy - h // 2, 0, mask.shape[0] - h)), int(np.clip(cx - w // 2, 0, mask.shape[1] - w)))


def lamella():
    root = RAW["fibsem"]
    if not (root / "key.csv").exists():
        return None
    rows = {r["image_id"]: r for r in csv.DictReader(open(root / "data.csv"))}
    key = {r["image_id"]: r for r in csv.DictReader(open(root / "key.csv"))}

    def load(iid):
        who = {key[iid][s]: tifffile.imread(root / rows[iid][f"label_{s}"]) for s in "ABCD"}
        return grey8(tifffile.imread(root / rows[iid]["image"])), who

    def colour(img, lab, alpha=0.45):
        rgb = np.stack([img] * 3, -1).astype(np.float32)
        for k, c in CLASS.items():
            rgb[lab == k] = (1 - alpha) * rgb[lab == k] + alpha * np.array(c, np.float32)
        return rgb.astype(np.uint8)

    img, who = load(LAMELLA_WHOLE)
    half = (img.shape[1] // 2, img.shape[0] // 2)
    pics = [save(img, "lamella.webp", half), save(colour(img, who["proofread"]), "lamella-labels.webp", half)]

    # where all three models agree with each other and differ from the person: the biggest such patch, with a margin
    img, who = load(LAMELLA_SHARED)
    p, m = who["proofread"], [who[f"model_{i}"] for i in (1, 2, 3)]
    shared = (m[0] == m[1]) & (m[1] == m[2]) & (m[0] != p)
    lab, n = ndi.label(shared)
    j = int(np.bincount(lab.ravel())[1:].argmax())
    ys, xs = ndi.find_objects(lab)[j]
    cy, cx = (ys.start + ys.stop) // 2, (xs.start + xs.stop) // 2
    H, W = 200, 300
    y0, x0 = int(np.clip(cy - H // 2, 0, img.shape[0] - H)), int(np.clip(cx - W // 2, 0, img.shape[1] - W))
    box = (slice(y0, y0 + H), slice(x0, x0 + W))
    ring = [(xs.start - x0 - 14) * 2, (ys.start - y0 - 14) * 2, (xs.stop - x0 + 14) * 2, (ys.stop - y0 + 14) * 2]
    for name, arr in (("shared-picture.webp", np.stack([img[box]] * 3, -1)),
                      ("shared-proofread.webp", colour(img[box], p[box], 0.55)),
                      ("shared-models.webp", colour(img[box], m[0][box], 0.55))):
        im = Image.fromarray(arr).resize((W * 2, H * 2), Image.NEAREST)
        ImageDraw.Draw(im).ellipse(ring, outline=(255, 255, 255), width=2)
        im.save(out_dir(DS) / name, quality=82, method=6)
        pics.append(name)
    facts = {"shared_image": LAMELLA_SHARED, "shared_patch_px": int((lab == j + 1).sum()),
             "shared_person_says": int(np.bincount(p[lab == j + 1]).argmax()),
             "shared_models_say": int(np.bincount(m[0][lab == j + 1]).argmax())}
    return pics, facts


def vesicles():
    root = RAW["cryoet"] / "CryoET_Synaptic_Vesicle"
    gt_path = root / "sample_groundtruth" / f"CryoET{VESICLE}_gt.tiff"
    if not gt_path.exists():
        return None
    vol = tifffile.imread(root / "image" / f"CryoET{VESICLE}.tiff")
    gt = tifffile.imread(gt_path) > 0
    cands = [tifffile.imread(p) > 0 for p in sorted((root / "segmentations").glob(f"CryoET{VESICLE}_pred_*.tif"))]
    # the candidate that marks nothing wrong and leaves the most out
    only_removes = [c for c in cands if not (c & ~gt).any()]
    cand = min(only_removes, key=lambda c: c.sum())
    Z = vol.shape[0]
    z = Z // 4 + int(gt[Z // 4: Z - Z // 4].reshape(Z - 2 * (Z // 4), -1).sum(1).argmax())
    y0, x0 = window(gt[z], 256, 256)
    box = (slice(y0, y0 + 256), slice(x0, x0 + 256))
    g = grey8(ndi.gaussian_filter(vol[z], 1))[box]
    size = (512, 512)
    pics = [save(g, "vesicle.webp", size, 70),
            save(tint(g, gt[z][box], TRUTH, 0.6), "vesicle-truth.webp", size, 70),
            save(tint(g, cand[z][box], CANDIDATE, 0.6), "vesicle-candidate.webp", size, 70)]
    return pics, {"vesicle_tomogram": VESICLE, "vesicle_slice": z, "vesicle_candidate_recall": round(float((cand & gt).sum() / gt.sum()), 3)}


def pieces(mask):
    """Connected pieces of a 3D mask (faces touching): how many, and the share of marked voxels in the largest."""
    lab, n = ndi.label(mask)
    sizes = np.bincount(lab.ravel())[1:]
    return {"pieces": int(n), "largest_share": round(float(sizes.max() / sizes.sum()), 4), "marked": round(float(mask.mean()), 3)}


def placenta():
    root = RAW["placenta"] / "Hackathon"
    if not (root / "sample_groundtruth" / f"{PLACENTA[0]}_gt.tif").exists():
        return None
    facts, pics = {}, []
    for cid in PLACENTA:
        gt_path = root / "sample_groundtruth" / f"{cid}_gt.tif"
        if not gt_path.exists():
            continue
        gt = tifffile.imread(gt_path) > 0
        rows = []
        for path in sorted((root / "segmentations").glob(f"{cid}_pred_*.tif")):
            m = tifffile.imread(path) > 0
            tp = int((m & gt).sum())
            rows.append({"pred": path.stem[-3:], "dice": round(2 * tp / (int(m.sum()) + int(gt.sum())), 3), **pieces(m)})
            print(f"  {cid} {rows[-1]}", flush=True)
        facts[cid] = {"truth": pieces(gt), "candidates": rows}
        print(f"  {cid} truth {facts[cid]['truth']}", flush=True)
        if cid == PLACENTA[0]:
            vol = tifffile.imread(root / "image" / f"{cid}.tif")
            z = vol.shape[0] // 2
            g = grey8(vol[z])
            pics = [save(g, "placenta.webp", quality=75), save(tint(g, gt[z], TRUTH), "placenta-truth.webp", quality=75)]
    return pics, {"placenta": facts}


def check():
    g = np.full((8, 8), 100, np.uint8)
    m = np.zeros((8, 8), bool); m[2:4, 2:4] = True
    t = tint(g, m, (200, 0, 0), 0.5)
    assert t[0, 0].tolist() == [100, 100, 100] and t[2, 2].tolist() == [150, 50, 50], t[2, 2]
    y, x = window(m, 4, 4)
    assert m[y:y + 4, x:x + 4].sum() == 4, (y, x)   # the window holds the whole blob
    blob = np.zeros((6, 6, 6), bool); blob[:3] = True; blob[5, 5, 5] = True
    assert pieces(blob) == {"pieces": 2, "largest_share": round(108 / 109, 4), "marked": 0.505}, pieces(blob)
    assert grey8(np.arange(100.0)).min() == 0 and grey8(np.arange(100.0)).max() == 255
    print("check passed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="rebuild even if the pictures are already there")
    ap.add_argument("--check", action="store_true", help="run the self-check and stop")
    args = ap.parse_args()
    if args.check:
        check()
        sys.exit()
    index_path = out_dir(DS) / "index.json"
    if index_path.exists() and not args.force:
        print(f"already built: {index_path} (use --force to rebuild)")
        sys.exit()
    pictures, facts = [], {}
    for name, part in (("lamella", lamella), ("vesicles", vesicles), ("placenta", placenta)):
        print(name, flush=True)
        got = part()
        if got is None:
            print(f"  raw data for {name} not found, skipped")
            continue
        pictures += got[0]
        facts.update(got[1])
    write_index(DS, {"title": "Teaching pictures for the Learn tab", "pictures": pictures, "facts": facts})
    size = sum(f.stat().st_size for f in out_dir(DS).iterdir())
    print(f"{len(pictures)} pictures in {out_dir(DS)}  {size / 1e6:.2f} MB")
    print(json.dumps({k: v for k, v in facts.items() if k != "placenta"}))
