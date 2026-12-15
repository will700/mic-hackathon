# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "tifffile", "imagecodecs", "pillow", "scikit-image", "scipy"]
# ///
"""Synaptic vesicles (cryoET) dataset -> small browser files.  uv run prep/cryoet.py [--force] [--only 008,020] [--check]

What the raw data is: 47 tomograms, each a float32 stack (Z, 512, 512) with Z from 25 to 135; 8 candidate masks per
tomogram and a truth mask for 5 of them, all uint8 0/1 on the same grid. The masks mark the vesicle MEMBRANE: rings
in a slice, hollow shells in 3D. Prediction numbers 001..376 are each used once, so they carry no meaning across
tomograms. The TIFFs hold no voxel size.

The whole cache has to stay under 40 MB (static hosting, phones on mobile data), so the display files are small:
the grid is halved in plane (256 x 256) and tall stacks are thinned to at most 64 display slices. Per tomogram, in
data/_web/cryoet/<id>/:
  img.webp        every display slice in one sheet, 8 tiles a row, 256 x 256 each. Grey levels are smoothed
                  (Gaussian, 1 px), averaged over each 2 x 2 x stride block and stretched to the 0.5..99.5 percentiles
  mask.u8.gz      gzip of one uint8 volume (display slices, 256, 256), slice by slice, row by row: bit i set =
                  candidate i (sorted by prediction number) marks any voxel of that block (so thin rings survive)
  truth.u8.gz     the same for the truth, values 0/1, only for the 5 that have one (fetched on "Show answer")
  thumb.webp, case.json (the numbers; also the "already done" marker)
The view builds its 3D surfaces from mask.u8.gz in the browser, so no meshes are stored.
All numbers in the index are computed on the full-resolution masks.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from common import RAW, out_dir, write_index

import argparse
import gzip
import json
import os
import re
import shutil
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import tifffile
from PIL import Image
from scipy import ndimage as ndi
from scipy.stats import spearmanr

DS = "cryoet"
SUB = "CryoET_Synaptic_Vesicle"
SPECK = 10        # a 3D connected piece under this many voxels counts as a speck
MIN_PIECE = 12    # a 2D piece of membrane under this many pixels is ignored when asking "is this ring closed?"
MIN_VES = 200     # a filled 3D object under this many voxels is not counted as a vesicle
FORMAT = 4        # version of the per-tomogram files; a case.json with another version is rebuilt
TILE = 256        # display grid in plane: the 512 x 512 slices halved
COLS = 8          # tiles per row of the slice sheet
MAX_SLICES = 64   # display slices per tomogram at most; taller stacks merge 2 or 3 raw slices into one
QUALITY = 30      # WebP quality of the slice sheet; the noise in these pictures is what costs bytes
ORANGE = (232, 89, 12)   # CANDIDATE[0] in web/lib.js, for the hero picture

PLANE8 = np.zeros((3, 3, 3), bool); PLANE8[1] = True                               # 8-connected inside a slice
PLANE4 = np.zeros((3, 3, 3), bool); PLANE4[1] = ndi.generate_binary_structure(2, 1)
PERIM_KERNEL = np.array([[[10, 2, 10], [2, 1, 2], [10, 2, 10]]], np.uint8)
PERIM_W = np.zeros(50)   # the weights scikit-image's measure.perimeter uses, applied per labelled piece
PERIM_W[[5, 7, 15, 17, 25, 27]] = 1
PERIM_W[[21, 33]] = np.sqrt(2)
PERIM_W[[13, 23]] = (1 + np.sqrt(2)) / 2


def r4(x):
    return None if x is None or not np.isfinite(x) else round(float(x), 4)


def fill_slices(m):
    """Fill the inside of every closed ring, slice by slice. An open arc stays as it is."""
    return np.stack([ndi.binary_fill_holes(s) for s in m])


def dice(a, b):
    s = int(a.sum()) + int(b.sum())
    return 2 * int((a & b).sum()) / s if s else 1.0


def vesicles(f):
    """3D objects of the filled mask big enough to be a vesicle -> (labels, ids, per-slice area table)."""
    lab, n = ndi.label(f)
    z = f.shape[0]
    table = np.bincount((lab * z + np.arange(z)[:, None, None]).ravel(), minlength=(n + 1) * z).reshape(n + 1, z)
    ids = np.flatnonzero(table.sum(1)[1:] >= MIN_VES) + 1
    return lab, ids, table


def shape_numbers(m, img):
    """Cheap properties of one mask that need no truth. Returns (numbers, filled mask on the full grid)."""
    n = int(m.sum())
    full_f = np.zeros_like(m)
    out = {"vox": n, "frac": r4(n / m.size * 100)}   # frac in percent
    if not n:
        return out, full_f
    # everything below runs on the mask's bounding box plus a margin
    box = tuple(slice(max(s.start - (0 if i == 0 else 4), 0), s.stop + (0 if i == 0 else 4))
                for i, s in enumerate(ndi.find_objects(m.astype(np.uint8))[0]))
    full_m, m, img = m, m[box], img[box]

    sizes = np.bincount(ndi.label(m, np.ones((3, 3, 3)))[0].ravel())[1:]
    out["cc"] = len(sizes)
    out["specks"] = int((sizes < SPECK).sum())
    out["lone"] = int((sizes == 1).sum())

    f = fill_slices(m)
    full_f[box] = f
    out["fill"] = r4(f.sum() / n)   # 1 = nothing enclosed; a thin closed ring around a 26 px vesicle gives about 2

    # 2D pieces: is the ring closed, and how round is what it encloses?
    lab2, k = ndi.label(f, PLANE8)
    flat = lab2.ravel()
    area = np.bincount(flat, minlength=k + 1)[1:]
    membrane = np.bincount(flat, weights=m.ravel(), minlength=k + 1)[1:]
    border = f & ~ndi.binary_erosion(f, PLANE4)
    code = ndi.convolve(border.astype(np.uint8), PERIM_KERNEL, mode="constant")
    perim = np.bincount(flat, weights=PERIM_W[code].ravel(), minlength=k + 1)[1:]
    piece = membrane >= MIN_PIECE
    closed = piece & (area > 1.15 * membrane)
    out["pieces"] = int(piece.sum())
    out["closed"] = r4(closed.sum() / piece.sum()) if piece.any() else None
    big = closed & (area >= 80)
    out["round"] = r4(np.median(np.minimum(4 * np.pi * area[big] / perim[big] ** 2, 1))) if big.any() else None

    # vesicles: 3D objects after filling
    _, ids, table = vesicles(f)
    out["ves"] = len(ids)
    if len(ids):
        dia = 2 * np.sqrt(table[ids].max(1) / np.pi)   # diameter of the widest cross-section
        p10, p50, p90 = np.percentile(dia, (10, 50, 90))
        out.update(dia=r4(p50), dia_lo=r4(p10), dia_hi=r4(p90), dia_spread=r4((p90 - p10) / p50),
                   zext=r4(np.median((table[ids] > 0).sum(1))))
    else:
        out.update(dia=None, dia_lo=None, dia_hi=None, dia_spread=None, zext=None)

    # picture: is the marked membrane darker than the 3 px band around it? In units of the picture's spread.
    band = (ndi.uniform_filter(m.astype(np.float32), size=(1, 7, 7)) > 1e-6) & ~m
    out["contrast"] = r4((img[band].mean() - img[m].mean()) / img.std()) if band.any() else None
    # does each slice look like the next? Real shells change slowly from slice to slice, noise does not.
    out["zcons"] = r4(dice(m[:-1], m[1:])) if m.shape[0] > 1 else None
    del full_m
    return out, full_f


def shrink(vol, stride, how):
    """(Z, 512, 512) -> (ceil(Z / stride), 256, 256): each 2 x 2 x stride block becomes its mean or its bitwise OR."""
    z, y, x = vol.shape
    v = vol.reshape(z, y // 2, 2, x // 2, 2)
    v = v.mean((2, 4)) if how == "mean" else np.bitwise_or.reduce(np.bitwise_or.reduce(v, 4), 2)
    f = np.mean if how == "mean" else np.bitwise_or.reduce
    return np.stack([f(v[i:i + stride], 0) for i in range(0, z, stride)])


def sheet(vol):
    """Lay the slices of a volume out as tiles, COLS a row."""
    z, y, x = vol.shape
    out = np.zeros((-(-z // COLS) * y, COLS * x), vol.dtype)
    for i in range(z):
        out[(i // COLS) * y:(i // COLS + 1) * y, (i % COLS) * x:(i % COLS + 1) * x] = vol[i]
    return out


def process(cid, force=False):
    out = out_dir(DS) / cid
    meta = out / "case.json"
    if meta.exists() and not force:
        old = json.loads(meta.read_text())
        if old.get("format") == FORMAT:
            return old
    root = RAW[DS] / SUB
    if out.exists():
        shutil.rmtree(out)   # also clears files of an older, larger format
    out.mkdir(parents=True)

    img = tifffile.imread(root / "image" / f"CryoET{cid}.tiff")
    files = sorted((root / "segmentations").glob(f"CryoET{cid}_pred_*.tif"))
    preds = [re.search(r"_pred_(\d+)", p.name)[1] for p in files]
    masks = [tifffile.imread(p) > 0 for p in files]
    gt_path = root / "sample_groundtruth" / f"CryoET{cid}_gt.tiff"
    gt = tifffile.imread(gt_path) > 0 if gt_path.exists() else None
    for name, m in zip(preds + ["gt"], masks + ([gt] if gt is not None else [])):
        assert m.shape == img.shape, (cid, name, m.shape, img.shape)
    Z = img.shape[0]
    n = len(masks)

    # display files
    stride = -(-Z // MAX_SLICES)
    small = shrink(ndi.gaussian_filter(img, (0, 1, 1)), stride, "mean")
    lo, hi = np.percentile(small, (0.5, 99.5))
    img8 = (np.clip((small - lo) / max(hi - lo, 1e-9), 0, 1) * 255).astype(np.uint8)
    Image.fromarray(sheet(img8)).save(out / "img.webp", quality=QUALITY, method=6)
    packed = np.zeros(img.shape, np.uint8)
    votes = np.zeros(img.shape, np.uint8)
    for i, m in enumerate(masks):
        packed |= m.astype(np.uint8) << i
        votes += m
    (out / "mask.u8.gz").write_bytes(gzip.compress(shrink(packed, stride, "or").tobytes(), 9, mtime=0))
    if gt is not None:
        (out / "truth.u8.gz").write_bytes(gzip.compress(shrink(gt.astype(np.uint8), stride, "or").tobytes(), 9, mtime=0))
    # the slice the view opens on: where most is marked by at least half of the candidates, looking only at the
    # middle half of the stack (the first and last slices are often the busiest, but the picture is poor there)
    agreed = (votes >= n / 2).reshape(Z, -1).sum(1)
    z0 = (Z // 4 + int(agreed[Z // 4:max(Z - Z // 4, Z // 4 + 1)].argmax())) // stride
    Image.fromarray(img8[z0]).resize((88, 88), Image.LANCZOS).save(out / "thumb.webp", quality=60)

    # numbers, full resolution
    cand, filled = [], []
    for name, m in zip(preds, masks):
        nums, f = shape_numbers(m, img)
        cand.append(nums)
        filled.append(f)
    size = [int(m.sum()) for m in masks]
    inter = [[size[i] if i == j else 0 for j in range(n)] for i in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            inter[i][j] = inter[j][i] = int((masks[i] & masks[j]).sum())
    dice_m = [[r4(2 * inter[i][j] / (size[i] + size[j])) if size[i] + size[j] else 1.0 for j in range(n)] for i in range(n)]
    # share of candidate i that lies inside candidate j; exactly 1 only when every voxel of i is in j
    inside = [[None if not size[i] else 1.0 if inter[i][j] == size[i] else min(r4(inter[i][j] / size[i]), 0.9999)
               for j in range(n)] for i in range(n)]
    for i, m in enumerate(masks):
        cand[i]["agree"] = r4(np.mean([dice_m[i][j] for j in range(n) if j != i]))
        # agreement with what most of the OTHER candidates say (at least half of them)
        cand[i]["maj"] = r4(dice(m, (votes - m) >= (n - 1) / 2))

    truth = None
    if gt is not None:
        truth, gt_f = shape_numbers(gt, img)
        lab_t, ids_t, _ = vesicles(gt_f)
        for i, m in enumerate(masks):
            tp = int((m & gt).sum())
            lab_c, ids_c, _ = vesicles(filled[i])
            cand[i]["t"] = {
                "dice": r4(dice(m, gt)),
                "prec": r4(tp / size[i]) if size[i] else None,       # share of the candidate's voxels that are true
                "rec": r4(tp / int(gt.sum())),                       # share of the true voxels the candidate found
                "dice_filled": r4(dice(filled[i], gt_f)),
                # a true vesicle counts as found when the candidate (filled) covers at least half of it, and a
                # candidate's vesicle counts as real when at least half of it lies inside the truth (filled)
                "obj_rec": r4((ndi.mean(filled[i], lab_t, ids_t) >= 0.5).mean()) if len(ids_t) else None,
                "obj_prec": r4((ndi.mean(gt_f, lab_c, ids_c) >= 0.5).mean()) if len(ids_c) else None,
            }

    case = {"id": cid, "format": FORMAT, "thumb": f"{cid}/thumb.webp", "raw_slices": Z, "stride": stride,
            "slices": len(img8), "z0": z0, "has_truth": gt is not None, "preds": preds,
            "cand": cand, "dice": dice_m, "inside": inside, "truth": truth}
    meta.write_text(json.dumps(case, separators=(",", ":")))
    return case


SIGNALS = [  # (key, plain name) of the truth-free numbers the view ranks against the true score
    ("agree", "Mean agreement with the other candidates"), ("maj", "Agreement with the majority of the others"),
    ("frac", "Volume marked"), ("cc", "Connected pieces"), ("specks", "Specks"), ("ves", "Vesicles"),
    ("dia", "Median vesicle diameter"), ("dia_spread", "Spread of vesicle diameters"), ("closed", "Closed rings"),
    ("round", "Roundness"), ("fill", "Fill ratio"), ("contrast", "Membrane darker than surroundings"),
    ("zcons", "Slice-to-slice consistency"),
]


def signal_table(cases):
    """For the tomograms with truth: how well does each truth-free number rank the candidates by true Dice?"""
    with_t = [c for c in cases if c["has_truth"]]
    rows = []
    for key, name in SIGNALS:
        xs, ys, within, hits = [], [], [], 0
        for c in with_t:
            x = [k.get(key) for k in c["cand"]]
            y = [k["t"]["dice"] for k in c["cand"]]
            if any(v is None for v in x):
                continue
            xs += x; ys += y
            rho = spearmanr(x, y)[0]
            if np.isfinite(rho):
                within.append(rho)
        if not within:
            continue
        mean_rho = float(np.mean(within))
        for c in with_t:   # does the candidate this number likes best have the best true Dice?
            x = [k.get(key) for k in c["cand"]]
            if any(v is None for v in x):
                continue
            y = [k["t"]["dice"] for k in c["cand"]]
            pick = int(np.argmax(x) if mean_rho >= 0 else np.argmin(x))
            hits += y[pick] == max(y)
        rows.append({"key": key, "name": name, "rho_pooled": r4(spearmanr(xs, ys)[0]), "rho_within": r4(mean_rho),
                     "rho_each": [r4(v) for v in within], "top1": int(hits), "of": len(with_t)})
    return rows


def write_hero(case):
    """One display slice, doubled in size, with the first candidate's marks in its colour."""
    out = out_dir(DS)
    z = case["z0"]
    tile = (z % COLS * TILE, z // COLS * TILE, z % COLS * TILE + TILE, z // COLS * TILE + TILE)
    g = np.asarray(Image.open(out / case["id"] / "img.webp").convert("RGB").crop(tile)).copy()
    vol = np.frombuffer(gzip.decompress((out / case["id"] / "mask.u8.gz").read_bytes()), np.uint8)
    m = (vol.reshape(-1, TILE, TILE)[z] & 1) > 0
    g[m] = (0.3 * g[m] + 0.7 * np.array(ORANGE)).astype(np.uint8)
    Image.fromarray(g).resize((512, 512), Image.NEAREST).save(out / "hero.webp", quality=80)
    return "hero.webp"


def check():
    """Self-check on a synthetic hollow sphere: one closed, round vesicle of the right size."""
    zz, yy, xx = np.mgrid[:40, :64, :64]
    r = np.sqrt((zz - 20) ** 2 + (yy - 32) ** 2 + (xx - 32) ** 2)
    shell = (r <= 13) & (r >= 11)
    nums, f = shape_numbers(shell, np.where(shell, 0.0, 1.0).astype(np.float32))
    assert nums["cc"] == 1 and nums["ves"] == 1 and nums["specks"] == 0, nums
    assert abs(nums["dia"] - 26) < 1.5 and nums["round"] > 0.9 and nums["contrast"] > 1, nums
    assert nums["closed"] > 0.6 and f.sum() > shell.sum(), nums   # the caps of a sphere are discs, not rings
    assert dice(shell, shell) == 1.0 and dice(shell, np.roll(shell, 30, 2)) < 0.2
    # display helpers: a one-voxel mark must survive shrinking, and the sheet must put slice 9 in row 1, column 1
    one = np.zeros((5, 512, 512), np.uint8); one[4, 101, 301] = 4
    small = shrink(one, 2, "or")
    assert small.shape == (3, 256, 256) and small[2, 50, 150] == 4 and small.sum() == 4, small.shape
    assert shrink(np.ones((5, 512, 512), np.float32), 2, "mean").max() == 1
    vol = np.zeros((10, 4, 4), np.uint8); vol[9] = 7
    assert sheet(vol).shape == (8, 32) and sheet(vol)[4:, 4:8].min() == 7 and sheet(vol).sum() == 7 * 16
    print("check passed:", nums)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="rebuild tomograms that are already done")
    ap.add_argument("--only", help="comma-separated tomogram ids, e.g. 008,020")
    ap.add_argument("--check", action="store_true", help="run the self-check and stop")
    ap.add_argument("--workers", type=int, default=max(1, min(6, (os.cpu_count() or 2) - 2)))
    args = ap.parse_args()
    if args.check:
        check()
        sys.exit()

    root = RAW[DS] / SUB
    if not root.exists():
        sys.exit(f"raw data not found under {RAW[DS]} (see the Data section of the repository README)")
    ids = sorted(p.stem[len("CryoET"):] for p in (root / "image").glob("CryoET*.tiff"))
    todo = [i for i in ids if not args.only or i in args.only.split(",")]
    t0 = time.time()
    done = {}
    with ProcessPoolExecutor(args.workers) as ex:
        futures = {ex.submit(process, cid, args.force): cid for cid in todo}
        for k, fut in enumerate(as_completed(futures), 1):
            c = fut.result()
            done[c["id"]] = c
            print(f"[{k}/{len(todo)}] {c['id']}  {c['raw_slices']} slices  {len(c['preds'])} candidates"
                  f"{'  with truth' if c['has_truth'] else ''}  ({time.time() - t0:.0f} s)", flush=True)

    # the index always covers every tomogram that has been prepared, also after a partial --only run
    out = out_dir(DS)
    cases = [json.loads((out / i / "case.json").read_text()) for i in ids if (out / i / "case.json").exists()]
    cases = [c for c in cases if c.get("format") == FORMAT]
    with_truth = [c for c in cases if c["has_truth"]]
    hero = write_hero((with_truth or cases)[0])
    per_case = sorted({len(c["preds"]) for c in cases})
    write_index(DS, {
        "title": "Synaptic vesicles (cryoET)",
        "summary": {
            "cases": len(cases),
            "candidates_per_case": per_case[0] if len(per_case) == 1 else f"{per_case[0]} to {per_case[-1]}",
            "with_truth": len(with_truth),
            "what": "3D pictures of frozen nerve endings; each candidate marks the membranes of the synaptic "
                    "vesicles, small bubbles that all have about the same size.",
            "hero": hero,
        },
        "tile": TILE, "cols": COLS, "voxel_nm": None,   # the TIFFs carry no voxel size
        "thresholds": {"speck": SPECK, "min_piece": MIN_PIECE, "min_vesicle": MIN_VES},
        "signals": signal_table(cases),
        "cases": cases,
    })
    size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print(f"{len(cases)} of {len(ids)} tomograms in {out}  {size / 1e6:.0f} MB  ({time.time() - t0:.0f} s)")
