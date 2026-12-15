# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "h5py"]
# ///
"""Outside data (track 1 step 3): SynapseNet vesicles (Zenodo 14330011, CC BY 4.0), room-temperature TEM tomograms with
real vesicle labels. Takes the 16 test + the first 40 train single-axis tomograms (sorted names), binary truth = labels > 0.
Writes data/_work/overnight/t1/cache/syn_<name>.npz (img float16, 'vote' = the REAL label, packed) and adds them to split.json
as dataset 'syn': one third sealed, the rest loop in halves. Read with python -I (untrusted download)."""
import glob, json, os, zlib
import h5py, numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
SRC = os.path.join(REPO, "data/outside/synapsenet/x/vesicles")
T1 = os.path.join(REPO, "data/_work/overnight/t1")
files = sorted(glob.glob(f"{SRC}/test/single_axis_tem/*.h5")) + sorted(glob.glob(f"{SRC}/train/single_axis_tem/*.h5"))[:40]
split = json.load(open(f"{T1}/split.json"))
names = []
for p in files:
    c = "syn_" + ("te" if "/test/" in p else "tr") + os.path.basename(p).split("-")[-1].split(".")[0]
    names.append(c)
    out = f"{T1}/cache/{c}.npz"
    if os.path.exists(out): continue
    with h5py.File(p, "r") as f:
        img = f["raw"][:].astype(np.float32); lab = f["labels/vesicles"][:] > 0
    lo, hi = np.percentile(img, [1, 99])
    img = np.clip((img - lo) / (hi - lo + 1e-8), 0, 1).astype(np.float16)
    np.savez_compressed(out, img=img, vote=np.packbits(lab, axis=-1), shape=np.array(lab.shape))
    print(c, lab.shape, round(float(lab.mean()), 4), flush=True)
rng = np.random.default_rng(zlib.crc32(b"t1-split-syn")); perm = list(rng.permutation(names))
ns = len(perm) // 3
for i, c in enumerate(perm):
    loop = perm[ns:]
    split[c] = {"dataset": "syn", "part": "sealed" if i < ns else "loop", "half": (loop.index(c) % 2) if c in loop else -1}
json.dump(split, open(f"{T1}/split.json", "w"), indent=1)
print(len(names), "synapse volumes;", ns, "sealed")
