# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "tifffile"]
# ///
"""Track 1 prep for 3D: per volume, a normalised image and the vote of the given candidates (the stand-in truth).

Vesicles: native 25x512x512, vote = 4 or more of 8. Placenta: 2x2x2 mean to 256^3, masks mean >= 0.5, vote = 3 or more of 10.
Never reads sample_groundtruth. Labelled volumes get an image and a vote too (the vote is never trained on for them).
Writes data/_work/overnight/t1/cache/{case}.npz (img float16, vote packed) and split.json.

Split: labelled volumes -> 'labelled'; placenta WL006/WL007 -> 'excluded' (vote fails there);
the rest shuffled with a fixed seed: one third 'sealed' (held back from the judge loop), the rest 'loop' in halves h0/h1.
"""
import glob, json, os, sys, zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np, tifffile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
OUT = os.path.join(REPO, "data/_work/overnight/t1/cache")
VES = os.path.join(REPO, "data/cryoet/CryoET_Synaptic_Vesicle")
PLA = os.path.join(REPO, "data/placenta/Hackathon")
LAB = {"CryoET008", "CryoET020", "CryoET024", "CryoET030", "CryoET042", "WL011", "WL019"}
EXCL = {"WL006", "WL007"}


def norm(a):
    lo, hi = np.percentile(a, [1, 99])
    return np.clip((a - lo) / (hi - lo + 1e-8), 0, 1).astype(np.float16)


def ds2(a):
    z, y, x = a.shape
    return a.astype(np.float32).reshape(z // 2, 2, y // 2, 2, x // 2, 2).mean(axis=(1, 3, 5))


def do(args):
    ds, case = args
    out = os.path.join(OUT, f"{case}.npz")
    if os.path.exists(out):
        return case, "cached"
    if ds == "ves":
        img = tifffile.imread(f"{VES}/image/{case}.tiff").astype(np.float32)
        files = sorted(glob.glob(f"{VES}/segmentations/{case}_pred_*.tif"))
        ms = [tifffile.imread(f) > 0 for f in files]
        k = 4
    else:
        img = ds2(tifffile.imread(f"{PLA}/image/{case}.tif"))
        files = sorted(glob.glob(f"{PLA}/segmentations/{case}_pred_*.tif"))
        ms = [ds2(tifffile.imread(f) > 0) >= 0.5 for f in files]
        k = 3
    vote = np.sum(ms, axis=0) >= k
    np.savez_compressed(out, img=norm(img), vote=np.packbits(vote, axis=-1), shape=np.array(vote.shape))
    return case, f"{img.shape} vote {vote.mean():.4f} n={len(files)}"


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = [("ves", os.path.basename(p).split(".")[0]) for p in sorted(glob.glob(f"{VES}/image/*.tiff"))]
    jobs += [("pla", os.path.basename(p).split(".")[0]) for p in sorted(glob.glob(f"{PLA}/image/*.tif"))]
    split = {}
    for ds in ("ves", "pla"):
        cs = [c for d, c in jobs if d == ds]
        free = [c for c in cs if c not in LAB and c not in EXCL]
        rng = np.random.default_rng(zlib.crc32(f"t1-split-{ds}".encode()))
        free = list(rng.permutation(free))
        ns = len(free) // 3
        sealed, loop = free[:ns], free[ns:]
        for c in cs:
            split[c] = {"dataset": ds, "part": "labelled" if c in LAB else "excluded" if c in EXCL else "sealed" if c in sealed else "loop",
                        "half": (loop.index(c) % 2) if c in loop else -1}
    json.dump(split, open(os.path.join(OUT, "..", "split.json"), "w"), indent=1)
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 6) as ex:
        for c, msg in ex.map(do, jobs):
            print(c, msg, flush=True)


if __name__ == "__main__":
    main()
