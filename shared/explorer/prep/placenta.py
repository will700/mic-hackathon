# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2", "tifffile", "imagecodecs", "pillow", "scipy"]
# ///
"""Placenta (synchrotron micro-CT) dataset -> small browser files.  uv run prep/placenta.py [--force] [--only WL011,WL019] [--check]

What the raw data is: 20 volumes WLNNN.tif, each float32 (512, 512, 512) with grey values scaled to 0..1 and no
voxel size in the file; 10 candidate masks per volume and a truth mask for 2 of them (WL011, WL019), all uint8 0/1
on the same grid, deflate-compressed. Prediction numbers 001..200 are each used once, so they carry no meaning
across volumes. The marked class is the tissue: about 85% of the block in the two truths, but from 1% to 89% across
candidates elsewhere (in WL006 and WL007 eight candidates mark under 5% and two mark most of the block). The
candidates look like one mask with one kind of damage each (cubes and balls cut out, blobs added, smoothing): some
pairs are identical and many lie exactly inside another.

The whole cache has to stay under 30 MB (static hosting, phones on mobile data). Per volume, in
data/_web/placenta/<id>/:
  img.webp        64 display slices in one sheet, 8 tiles a row, 256 x 256 each: the mean of every 2 x 2 x 8 block
                  of voxels, stretched to the 0.5..99.5 percentiles
  mask.u16.gz     gzip of one little-endian uint16 volume (64, 256, 256), slice by slice, row by row: bit i set =
                  candidate i (sorted by prediction number) marks at least half of the voxels of that block
  truth.u8.gz     the same for the truth, values 0/1, only for the 2 that have one (fetched on "Show answer")
  thumb.webp, case.json (the numbers; also the "already done" marker)
The view builds its 3D surfaces from mask.u16.gz in the browser, so no meshes are stored.

Numbers: volume share, Dice between candidates, containment and the scores against the truth are exact, on the full
512 grid. The shape numbers (pieces, largest piece, specks, holes, surface, near joins, contrast, edge) are measured
on the grid halved each way (256 cubed; a voxel there is marked when at least 4 of its 8 are).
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

DS = "placenta"
SUB = "Hackathon"
FORMAT = 1        # version of the per-volume files; a case.json with another version is rebuilt
F = 2             # the shape numbers are measured on the grid shrunk this many times each way
SPECK = 10        # a connected piece under this many voxels of that grid counts as a speck
XYF, ZF = 2, 8    # display grid: voxels per display pixel in plane, raw slices per display slice
COLS = 8          # tiles per row of the slice sheet
QUALITY = 55      # WebP quality of the slice sheet
ORANGE = (232, 89, 12)   # CANDIDATE[0] in web/lib.js, for the hero picture
ALL26 = np.ones((3, 3, 3), bool)   # voxels that touch by a face, an edge or a corner are one piece


def r4(x):
    return None if x is None or not np.isfinite(x) else round(float(x), 4)


def pool(a, fz, fy, fx):
    """Sum over blocks of fz x fy x fx."""
    z, y, x = a.shape
    return a.reshape(z // fz, fz, y // fy, fy, x // fx, fx).sum((1, 3, 5), dtype=np.float32 if a.dtype.kind == "f" else np.uint16)


def shape_numbers(m, img, grad):
    """Cheap properties of one mask that need no truth. m, img and grad (how fast the picture changes) share a grid."""
    n = int(m.sum())
    if not n or n == m.size:
        return dict(cc=int(bool(n)), big=None, specks=0, holes=0, sv=None, joins=0, contrast=None, edge=None)
    lab, k = ndi.label(m, ALL26)
    sizes = np.bincount(lab.ravel())[1:]
    # pieces of "not marked" (joined by faces only) that do not reach the outside of the block
    lab0, k0 = ndi.label(~m)
    outside = np.unique(np.concatenate([f.ravel() for f in (lab0[0], lab0[-1], lab0[:, 0], lab0[:, -1], lab0[:, :, 0], lab0[:, :, -1])]))
    faces = sum(int((m.swapaxes(0, ax)[1:] != m.swapaxes(0, ax)[:-1]).sum()) for ax in range(3))
    rim = m & ~ndi.binary_erosion(m, border_value=1)   # marked voxels with an unmarked neighbour
    return dict(
        cc=int(k), big=r4(sizes.max() / n), specks=int((sizes < SPECK).sum()),
        holes=int(k0 - (outside > 0).sum()),
        sv=r4(faces / n),
        # pieces that fuse with another one when the mask grows by one voxel: branches cut by hair-thin gaps
        joins=int(k - ndi.label(ndi.binary_dilation(m), ALL26)[1]),
        contrast=r4((img[m].mean() - img[~m].mean()) / img.std()),
        # does the outline sit where the picture changes? 1 = no more than anywhere else
        edge=r4(grad[rim].mean() / grad.mean()),
    )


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
        shutil.rmtree(out)
    out.mkdir(parents=True)

    raw = tifffile.memmap(root / "image" / f"{cid}.tif", mode="r")   # 537 MB, read a slab at a time
    Z, Y, X = raw.shape
    assert Z % ZF == 0 and Y % (XYF * F) == 0 and X % (XYF * F) == 0 and ZF % F == 0 and XYF % F == 0, raw.shape
    img = np.concatenate([pool(np.asarray(raw[z:z + 64]), F, F, F) for z in range(0, Z, 64)]) / F ** 3   # the numbers grid
    grad = np.sqrt(sum(g * g for g in np.gradient(img)))
    files = sorted((root / "segmentations").glob(f"{cid}_pred_*.tif"))
    preds = [re.search(r"_pred_(\d+)", p.name)[1] for p in files]
    gt_path = root / "sample_groundtruth" / f"{cid}_gt.tif"
    n = len(files)

    # display picture
    small = pool(img, ZF // F, XYF // F, XYF // F) / ((ZF // F) * (XYF // F) ** 2)
    lo, hi = np.percentile(small, (0.5, 99.5))
    img8 = (np.clip((small - lo) / max(hi - lo, 1e-9), 0, 1) * 255).astype(np.uint8)
    Image.fromarray(sheet(img8)).save(out / "img.webp", quality=QUALITY, method=6)

    def load(path):
        """One mask -> (bits of the full grid packed 8 to a byte, numbers grid, display grid, voxel count)."""
        m = tifffile.imread(path)
        assert m.shape == raw.shape and m.max() <= 1, (path.name, m.shape, m.max())
        half = pool(m, F, F, F)
        shown = pool(half, ZF // F, XYF // F, XYF // F) * 2 >= ZF * XYF * XYF
        return np.packbits(m).view(np.uint64), half * 2 >= F ** 3, shown, int(m.sum())

    count = lambda bits: int(np.bitwise_count(bits).sum(dtype=np.int64))
    packed = np.zeros(small.shape, np.uint16)
    votes = np.zeros(raw.shape, np.uint8)
    bits, size, cand = [], [], []
    for i, p in enumerate(files):
        b, half, shown, s = load(p)
        bits.append(b); size.append(s)
        votes += np.unpackbits(b.view(np.uint8)).reshape(raw.shape)
        packed |= shown.astype(np.uint16) << i
        cand.append({"vox": s, "frac": r4(s / raw.size), **shape_numbers(half, img, grad)})
    (out / "mask.u16.gz").write_bytes(gzip.compress(packed.astype("<u2").tobytes(), 9, mtime=0))

    inter = [[size[i] if i == j else 0 for j in range(n)] for i in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            inter[i][j] = inter[j][i] = count(bits[i] & bits[j])
    dice_m = [[r4(2 * inter[i][j] / (size[i] + size[j])) if size[i] + size[j] else 1.0 for j in range(n)] for i in range(n)]
    # share of candidate i that lies inside candidate j; exactly 1 only when every voxel of i is in j
    inside = [[None if not size[i] else 1.0 if inter[i][j] == size[i] else min(r4(inter[i][j] / size[i]), 0.9999)
               for j in range(n)] for i in range(n)]
    for i in range(n):
        cand[i]["agree"] = r4(np.mean([dice_m[i][j] for j in range(n) if j != i]))
        # agreement with what most of the OTHER candidates say (at least half of them)
        mine = np.unpackbits(bits[i].view(np.uint8)).reshape(raw.shape)
        most = np.packbits((votes - mine) * 2 >= n - 1).view(np.uint64)
        cand[i]["maj"] = r4(2 * count(bits[i] & most) / (size[i] + count(most)))
    del mine, most

    truth = None
    if gt_path.exists():
        b, half, shown, s = load(gt_path)
        truth = {"vox": s, "frac": r4(s / raw.size), **shape_numbers(half, img, grad)}
        (out / "truth.u8.gz").write_bytes(gzip.compress(shown.astype(np.uint8).tobytes(), 9, mtime=0))
        for i in range(n):
            tp = count(bits[i] & b)
            cand[i]["t"] = {
                "dice": r4(2 * tp / (size[i] + s)),
                # exactly 1 only when nothing is wrong (prec) or nothing is missing (rec)
                "prec": 1.0 if tp == size[i] else min(r4(tp / size[i]), 0.9999),   # share of the candidate's voxels that are true
                "rec": 1.0 if tp == s else min(r4(tp / s), 0.9999),               # share of the true voxels the candidate found
            }

    # the slice the view opens on: where the candidates disagree most, in the middle half of the stack
    v = pool(votes, ZF, 1, 1).reshape(Z // ZF, -1)
    split = ((v > 0) & (v < n * ZF)).sum(1)
    q = len(split) // 4
    z0 = q + int(split[q:len(split) - q].argmax())
    Image.fromarray(img8[z0]).resize((88, 88), Image.LANCZOS).save(out / "thumb.webp", quality=60)

    case = {"id": cid, "format": FORMAT, "thumb": f"{cid}/thumb.webp", "raw": [Z, Y, X], "xyf": XYF, "zf": ZF,
            "slices": len(img8), "z0": z0, "has_truth": truth is not None, "preds": preds,
            "cand": cand, "dice": dice_m, "inside": inside, "truth": truth}
    meta.write_text(json.dumps(case, separators=(",", ":")))
    return case


SIGNALS = [  # (key, plain name) of the truth-free numbers the view ranks against the true score
    ("agree", "Mean agreement with the other candidates"), ("maj", "Agreement with the majority of the others"),
    ("frac", "Share of the block marked"), ("cc", "Pieces"), ("big", "Largest piece"), ("specks", "Specks"),
    ("holes", "Holes"), ("sv", "Surface divided by volume"), ("joins", "Near joins"),
    ("contrast", "Picture inside against outside"), ("edge", "Outline on picture edges"),
]


def signal_table(cases):
    """For the volumes with truth: how well does each truth-free number rank the candidates by true Dice?"""
    with_t = [c for c in cases if c["has_truth"]]
    rows = []
    for key, name in SIGNALS:
        xs, ys, within, hits, used = [], [], [], 0, []
        for c in with_t:
            x = [k.get(key) for k in c["cand"]]
            y = [k["t"]["dice"] for k in c["cand"]]
            if any(v is None for v in x):
                continue
            xs += x; ys += y
            rho = spearmanr(x, y)[0]
            if np.isfinite(rho):
                within.append(rho); used.append((x, y))
        if not within:
            continue
        mean_rho = float(np.mean(within))
        for x, y in used:   # does the candidate this number likes best have the best true Dice?
            pick = int(np.argmax(x) if mean_rho >= 0 else np.argmin(x))
            hits += y[pick] == max(y)
        rows.append({"key": key, "name": name, "rho_pooled": r4(spearmanr(xs, ys)[0]), "rho_within": r4(mean_rho),
                     "rho_each": [r4(v) for v in within], "top1": int(hits), "of": len(used)})
    return rows


def write_hero(case):
    """One display slice, doubled in size, with the first candidate's marks in its colour."""
    out = out_dir(DS)
    z, T = case["z0"], case["raw"][1] // XYF
    tile = (z % COLS * T, z // COLS * T, z % COLS * T + T, z // COLS * T + T)
    g = np.asarray(Image.open(out / case["id"] / "img.webp").convert("RGB").crop(tile)).copy()
    vol = np.frombuffer(gzip.decompress((out / case["id"] / "mask.u16.gz").read_bytes()), "<u2")
    m = (vol.reshape(-1, T, T)[z] & 1) > 0
    g[m] = (0.6 * g[m] + 0.4 * np.array(ORANGE)).astype(np.uint8)
    Image.fromarray(g).resize((2 * T, 2 * T), Image.NEAREST).save(out / "hero.webp", quality=80)
    return "hero.webp"


def check():
    """Self-check on shapes with known answers."""
    m = np.zeros((24, 24, 24), bool)
    m[2:10, 2:10, 2:10] = True; m[5, 5, 5] = False   # a cube with one closed pocket
    m[11:20, 2:10, 2:10] = True                      # a second cube, one empty voxel layer away
    m[22, 22, 22] = True                             # a speck, far from both
    img = m.astype(np.float32) + 0.01 * np.arange(24, dtype=np.float32)[:, None, None]
    grad = np.sqrt(sum(g * g for g in np.gradient(img)))
    nums = shape_numbers(m, img, grad)
    assert nums["cc"] == 3 and nums["specks"] == 1 and nums["holes"] == 1 and nums["joins"] == 1, nums
    assert nums["contrast"] > 1 and nums["edge"] > 1 and 0.5 < nums["big"] < 0.6, nums
    assert pool(np.ones((4, 4, 8), np.uint8), 2, 2, 4).tolist() == [[[16, 16], [16, 16]], [[16, 16], [16, 16]]]
    vol = np.zeros((10, 4, 4), np.uint8); vol[9] = 7
    assert sheet(vol).shape == (8, 32) and sheet(vol)[4:, 4:8].min() == 7 and sheet(vol).sum() == 7 * 16
    print("check passed:", nums)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="rebuild volumes that are already done")
    ap.add_argument("--only", help="comma-separated volume ids, e.g. WL011,WL019")
    ap.add_argument("--check", action="store_true", help="run the self-check and stop")
    ap.add_argument("--workers", type=int, default=max(1, min(4, (os.cpu_count() or 2) - 2)))   # about 1.5 GB each
    args = ap.parse_args()
    if args.check:
        check()
        sys.exit()

    root = RAW[DS] / SUB
    if not (root / "image").exists():
        sys.exit(f"raw data not found under {RAW[DS]} (see the Data section of the repository README)")
    ids = sorted(p.stem for p in (root / "image").glob("WL*.tif"))
    todo = [i for i in ids if not args.only or i in args.only.split(",")]
    t0 = time.time()
    with ProcessPoolExecutor(args.workers) as ex:
        futures = {ex.submit(process, cid, args.force): cid for cid in todo}
        for k, fut in enumerate(as_completed(futures), 1):
            c = fut.result()
            print(f"[{k}/{len(todo)}] {c['id']}  {len(c['preds'])} candidates"
                  f"{'  with truth' if c['has_truth'] else ''}  ({time.time() - t0:.0f} s)", flush=True)

    # the index always covers every volume that has been prepared, also after a partial --only run
    out = out_dir(DS)
    cases = [json.loads((out / i / "case.json").read_text()) for i in ids if (out / i / "case.json").exists()]
    cases = [c for c in cases if c.get("format") == FORMAT]
    with_truth = [c for c in cases if c["has_truth"]]
    tiles = {(c["raw"][2] // c["xyf"], c["raw"][1] // c["xyf"]) for c in cases}
    assert len(tiles) == 1, f"the view expects one tile size for all volumes, found {tiles}"
    per_case = sorted({len(c["preds"]) for c in cases})
    write_index(DS, {
        "title": "Placenta (micro-CT)",
        "summary": {
            "cases": len(cases),
            "candidates_per_case": per_case[0] if len(per_case) == 1 else f"{per_case[0]} to {per_case[-1]}",
            "with_truth": len(with_truth),
            "what": "3D X-ray pictures of small blocks of human placenta; each candidate marks the villous tree, "
                    "the branching tissue that carries the baby's blood vessels.",
            "hero": write_hero((with_truth or cases)[0]),
        },
        "w": tiles.pop()[0], "h": cases[0]["raw"][1] // cases[0]["xyf"], "cols": COLS,
        "voxel_um": None,   # the TIFFs carry no voxel size
        "numbers_factor": F, "thresholds": {"speck": SPECK},
        "signals": signal_table(cases),
        "cases": cases,
    })
    size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print(f"{len(cases)} of {len(ids)} volumes in {out}  {size / 1e6:.1f} MB  ({time.time() - t0:.0f} s)")
