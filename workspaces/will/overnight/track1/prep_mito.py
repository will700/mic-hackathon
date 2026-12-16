# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "nibabel"]
# ///
"""A second outside dataset (reserve list 3): MitoEM 2.0 (Zenodo 17635006, CC BY 4.0), mitochondria in FIB-SEM of six tissues
(beta, jurkat, macro, podo, sperm, stem). A structure we never designed for. One central crop (up to 96 x 384 x 384) per volume,
binary truth = label > 0 (mitochondrion or its boundary). Halves by tissue, so every model predicts tissues it never saw:
h0 = beta, jurkat, macro; h1 = podo, sperm, stem. All 'loop' (the judge is applied unchanged; nothing is chosen on it).
Writes t1/cache/mito_<name>.npz and adds dataset 'mito' to split.json. Read with python -I (download)."""
import glob, json, os
import nibabel as nib, numpy as np
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")); SRC = os.path.join(REPO, "data/outside/mitoem2/x")
T1 = os.path.join(REPO, "data/_work/overnight/t1"); split = json.load(open(f"{T1}/split.json"))
H0 = {"beta", "jurkat", "macro"}
for p in sorted(glob.glob(f"{SRC}/*/images*/*_0000.nii.gz")):
    base = os.path.basename(p).replace("_0000.nii.gz", ""); tissue = base.split("_")[0].replace("me2-", "")
    lab = p.replace("images", "labels").replace("_0000.nii.gz", ".nii.gz")
    if not os.path.exists(lab): continue
    c = "mito_" + base.replace("me2-", ""); out = f"{T1}/cache/{c}.npz"
    if not os.path.exists(out):
        img = np.asarray(nib.load(p).dataobj); t = np.asarray(nib.load(lab).dataobj) > 0
        img = np.transpose(img, (2, 1, 0)); t = np.transpose(t, (2, 1, 0))  # nifti x,y,z -> z,y,x
        sz = (min(96, img.shape[0]), min(384, img.shape[1]), min(384, img.shape[2]))
        st = [(n - s) // 2 for n, s in zip(img.shape, sz)]; sl = tuple(slice(a, a + s) for a, s in zip(st, sz))
        a = img[sl].astype(np.float32); lo, hi = np.percentile(a, [1, 99]); a = np.clip((a - lo) / (hi - lo + 1e-8), 0, 1)
        np.savez_compressed(out, img=a.astype(np.float16), vote=np.packbits(t[sl], axis=-1), shape=np.array(t[sl].shape))
        print(c, img.shape, "->", sz, "mito share", round(float(t[sl].mean()), 3), flush=True)
    split[c] = {"dataset": "mito", "part": "loop", "half": 0 if tissue in H0 else 1}
json.dump(split, open(f"{T1}/split.json", "w"), indent=1)
print(sum(v["dataset"] == "mito" for v in split.values()), "mito volumes")
