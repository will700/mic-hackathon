# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "tifffile", "imagecodecs", "pillow", "scipy"]
# ///
"""Pictures and numbers for the explorer's Samples tab: what each of the three samples is, with flipbooks of one
3D case per set and point clouds for a 3D view. Writes data/_web/samples/. Run from shared/explorer:
uv run prep/samples.py [--force]   (about 10 s)"""
import csv, json, sys, pathlib
from pathlib import Path
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from common import RAW, out_dir

import numpy as np
import tifffile
from PIL import Image
from scipy import ndimage as ndi

OUT = out_dir("samples")
if (OUT / "stats.json").exists() and "--force" not in sys.argv:
    print(f"{OUT} already built; pass --force to rebuild")
    sys.exit(0)
VES = RAW["cryoet"] / "CryoET_Synaptic_Vesicle"
PLA = RAW["placenta"] / "Hackathon"
LAM = RAW["fibsem"]
TRUTH = (47, 107, 255)  # lib.js TRUTH: blue only ever means the known answer
stats = {}


def u8(a, lo=None, hi=None):
    if lo is None:
        lo, hi = np.percentile(a, [1, 99.5])
    return (np.clip((a - lo) / (hi - lo + 1e-9), 0, 1) * 255).astype(np.uint8)


def save(img, name, **kw):
    img.save(OUT / name, **kw)


def outline(mask, rgb, width=1, fill=60):
    m = mask.astype(bool)
    edge = m & ~ndi.binary_erosion(m, iterations=width)
    out = np.zeros(m.shape + (4,), np.uint8)
    out[m] = (*rgb, fill)
    out[edge] = (*rgb, 255)
    return Image.fromarray(out, "RGBA")


# ---------- Lamella ----------
CLS = {1: (245, 166, 35), 2: (46, 158, 79), 3: (229, 56, 59), 4: (242, 210, 27)}  # lib.js LAMELLA_CLASSES: GIS, lamella, cracks, vacuum
rows = list(csv.DictReader(open(LAM / "data.csv")))
key = {r["image_id"]: r for r in csv.DictReader(open(LAM / "key.csv"))}


def lam_colour(lab):
    out = np.zeros(lab.shape + (4,), np.uint8)
    for c, rgb in CLS.items():
        out[lab == c] = (*rgb, 140 if c != 4 else 90)
    return Image.fromarray(out, "RGBA")


picks = ["img_0001", "img_0030", "img_0060", "img_0090", "img_0120", "img_0160"]
fracs = []
for r in rows:
    pass
for i, iid in enumerate(picks):
    r = next(x for x in rows if x["image_id"] == iid)
    im = tifffile.imread(LAM / r["image"])
    if im.ndim == 3:
        im = im[..., 0]
    g = Image.fromarray(u8(im.astype(np.float32))).resize((768, 512), Image.LANCZOS)
    save(g, f"lam_{i}.webp", quality=82)
    for slot in "ABCD":
        role = key[iid][slot]
        lab = tifffile.imread(LAM / r[f"label_{slot}"])
        ov = lam_colour(lab).resize((768, 512), Image.NEAREST)
        if i == 0 or role == "proofread":
            save(ov, f"lam_{i}_{role}.png", optimize=True)
        if role == "proofread":
            fr = {int(c): float((lab == c).mean()) for c in range(5)}
            fracs.append(fr)
stats["lamella"] = {"images": len(rows), "picks": picks, "class_frac_mean": {c: round(float(np.mean([f[c] for f in fracs])), 3) for c in range(5)}}

# ---------- Vesicles (CryoET008, has a true answer) ----------
vol = tifffile.imread(VES / "image" / "CryoET008.tiff").astype(np.float32)
gt = tifffile.imread(VES / "sample_groundtruth" / "CryoET008_gt.tiff")
lo, hi = np.percentile(vol[::4], [1, 99.5])
Z = vol.shape[0]
zs = list(range(4, Z - 4, 2))
S = 256
frames = np.stack([np.asarray(Image.fromarray(u8(vol[z], lo, hi)).resize((S, S), Image.LANCZOS)) for z in zs])
masks = np.stack([np.asarray(Image.fromarray(gt[z] * 255).resize((S, S), Image.NEAREST)) > 0 for z in zs])
cols = 8
rows_n = int(np.ceil(len(zs) / cols))
sheet = np.zeros((rows_n * S, cols * S), np.uint8)
msheet = np.zeros((rows_n * S, cols * S), bool)
for k in range(len(zs)):
    y, x = divmod(k, cols)
    sheet[y * S:(y + 1) * S, x * S:(x + 1) * S] = frames[k]
    msheet[y * S:(y + 1) * S, x * S:(x + 1) * S] = masks[k]
save(Image.fromarray(sheet), "ves_sheet.webp", quality=78)
save(outline(msheet, TRUTH), "ves_mask_sheet.png", optimize=True)
zmid = Z // 2
# denoise a little for the hero picture (cryo-ET is very noisy): average 5 slices
hero = u8(vol[zmid - 2:zmid + 3].mean(0))
save(Image.fromarray(hero), "ves_hero.webp", quality=85)
save(outline(gt[zmid], TRUTH, 2), "ves_hero_gt.png", optimize=True)
# candidate agreement on the hero slice
preds = sorted((VES / "segmentations").glob("CryoET008_pred_*.tif"))
agree = np.zeros(gt.shape[1:], np.float32)
for p in preds:
    with tifffile.TiffFile(p) as t:
        agree += t.pages[zmid].asarray() > 0
agree /= len(preds)
stats["ves_candidates_hero"] = len(preds)
heat = np.zeros(agree.shape + (4,), np.uint8)
t = agree
heat[..., :3] = (232, 89, 12)  # lib.js CANDIDATE[0]  # one hue; opacity = share of candidates that mark the pixel
heat[..., 3] = (t * 235).astype(np.uint8)
save(Image.fromarray(heat, "RGBA"), "ves_agree.png", optimize=True)
# vesicle list for the 3D view
lab, n = ndi.label(gt)
idx = np.arange(1, n + 1)
ves = []
for sl in ndi.find_objects(lab):  # labels are hollow membrane shells, so size comes from the bounding box
    ext = [(q.stop - q.start) for q in sl]
    if min(ext[1:]) < 4:
        continue
    c = [(q.start + q.stop - 1) / 2 for q in sl]
    ves.append([round(c[2], 1), round(c[1], 1), round(c[0], 1), round((ext[1] + ext[2]) / 4, 2)])
radii = np.array([v[3] for v in ves])
stats["vesicles"] = {"case": "CryoET008", "shape": list(vol.shape), "zs": zs, "cols": cols, "tile": S, "count": len(ves),
                     "radius_px_median": round(float(np.median(radii)), 2), "radius_px_iqr": [round(float(x), 2) for x in np.percentile(radii, [25, 75])],
                     "fg_frac": round(float(gt.mean()), 4)}
json.dump(ves, open(OUT / "ves_points.json", "w"), separators=(",", ":"))

# ---------- Placenta (WL011, has a true answer) ----------
with tifffile.TiffFile(PLA / "image" / "WL011.tif") as tf:
    D = len(tf.pages)
    zs = list(range(4, D, 8))
    pf = [tf.pages[z].asarray() for z in zs]
    pmid = tf.pages[D // 2].asarray()
with tifffile.TiffFile(PLA / "sample_groundtruth" / "WL011_gt.tif") as tf:
    pg = tf.asarray()
plo, phi = np.percentile(np.stack(pf[::4]), [2, 98])
frames = np.stack([np.asarray(Image.fromarray(u8(f, plo, phi)).resize((S, S), Image.LANCZOS)) for f in pf])
masks = np.stack([np.asarray(Image.fromarray(pg[z] * 255).resize((S, S), Image.NEAREST)) > 0 for z in zs])
rows_n = int(np.ceil(len(zs) / cols))
sheet = np.zeros((rows_n * S, cols * S), np.uint8)
msheet = np.zeros((rows_n * S, cols * S), bool)
for k in range(len(zs)):
    y, x = divmod(k, cols)
    sheet[y * S:(y + 1) * S, x * S:(x + 1) * S] = frames[k]
    msheet[y * S:(y + 1) * S, x * S:(x + 1) * S] = masks[k]
save(Image.fromarray(sheet), "pla_sheet.webp", quality=78)
save(outline(msheet, TRUTH, fill=0), "pla_mask_sheet.png", optimize=True)
save(Image.fromarray(u8(pmid, plo, phi)), "pla_hero.webp", quality=85)
save(outline(pg[D // 2], TRUTH, 2, fill=35), "pla_hero_gt.png", optimize=True)
ppreds = sorted((PLA / "segmentations").glob("WL011_pred_*.tif"))
agree = np.zeros(pg.shape[1:], np.float32)
for p in ppreds:
    with tifffile.TiffFile(p) as t:
        agree += t.pages[D // 2].asarray() > 0
agree /= len(ppreds)
t = agree
heat = np.zeros(agree.shape + (4,), np.uint8)
heat[..., :3] = (232, 89, 12)  # lib.js CANDIDATE[0]  # one hue; opacity = share of candidates that mark the pixel
heat[..., 3] = (t * 235).astype(np.uint8)
save(Image.fromarray(heat, "RGBA"), "pla_agree.png", optimize=True)
# 3D point cloud of the tree surface, 4x downsampled
small = pg.reshape(128, 4, 128, 4, 128, 4).mean((1, 3, 5)) > 0.5
surf = small & ~ndi.binary_erosion(small, border_value=1)
pts = np.argwhere(surf)  # z, y, x
rng = np.random.default_rng(0)
if len(pts) > 22000:
    pts = pts[rng.choice(len(pts), 22000, replace=False)]
json.dump(pts[:, ::-1].astype(int).ravel().tolist(), open(OUT / "pla_points.json", "w"), separators=(",", ":"))
plab, pn = ndi.label(pg[::2, ::2, ::2])
psz = np.bincount(plab.ravel())[1:]
stats["placenta"] = {"case": "WL011", "shape": list(pg.shape), "zs": zs, "cols": cols, "tile": S, "fg_frac": round(float(pg.mean()), 4),
                     "components_half_res": int(pn), "largest_component_frac": round(float(psz.max() / psz.sum()), 4),
                     "candidates": len(ppreds), "surface_points": int(len(pts))}

# ---------- Counts across each 3D set ----------
for name, root, ext in (("vesicles", VES, ".tiff"), ("placenta", PLA, ".tif")):
    cases = sorted(p.stem for p in (root / "image").glob("*" + ext))
    per = {c: len(list((root / "segmentations").glob(c + "_pred_*"))) for c in cases}
    shapes = {}
    for c in cases:
        with tifffile.TiffFile(root / "image" / (c + ext)) as tf:
            shapes[c] = [len(tf.pages), *tf.pages[0].shape]
    stats[name + "_set"] = {"cases": len(cases), "candidates_min": min(per.values()), "candidates_max": max(per.values()),
                            "candidates_total": sum(per.values()), "with_truth": len(list((root / "sample_groundtruth").iterdir())),
                            "depths": sorted(set(s[0] for s in shapes.values())), "xy": sorted(set(tuple(s[1:]) for s in shapes.values()))}
json.dump(stats, open(OUT / "stats.json", "w"), indent=1)
print(f"wrote {OUT}")
