# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas"]
# ///
"""E20 (from the second 16 Dec call: 'no one-mask check sees smooth blobs in the wrong place'): does the placenta reference see them?
For each given placenta mask (16 loop + sealed volumes, half size), add one smooth ellipsoid blob of 1% or 3% of the volume, centred in a place that the vote calls
background. Score before and after with: the reference (Dice with u2d_s0 trained on the other half) and size (bigger = better). Report how often each score
prefers the clean mask over the blobbed one (AUROC of clean vs blobbed, paired). usage: uv run blobs.py -> e20/report_e20.md"""
import json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd, scipy.ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "../e1"))


def run(c):
    from sam_checks import volume, W
    _, M = volume(c, "placenta"); z = np.load(f"{W}/t1/cache/{c}.npz"); sh = tuple(z["shape"]); vote = np.unpackbits(z["vote"], axis=-1)[..., : sh[-1]] > 0
    ref = M[f"{c}/u2d_s0"][1] > 0; rng = np.random.default_rng(abs(hash(c)) % 2**32); rows = []
    d = lambda a, b: float(2 * (a & b).sum() / max(a.sum() + b.sum(), 1))
    bg = np.argwhere(ndi.binary_erosion(~vote, iterations=8))
    for k, (s, m) in M.items():
        if s != "given": continue
        m = m > 0
        for share in (0.01, 0.03):
            r = (share * m.size * 3 / (4 * np.pi)) ** (1 / 3); cz, cy, cx = bg[rng.integers(len(bg))]
            zz, yy, xx = np.ogrid[: m.shape[0], : m.shape[1], : m.shape[2]]
            blob = ((zz - cz) / (r * 0.8)) ** 2 + ((yy - cy) / r) ** 2 + ((xx - cx) / (r * 1.2)) ** 2 <= 1
            mb = m | blob
            rows.append(dict(case=c, share=share, ref_clean=d(m, ref), ref_blob=d(mb, ref), size_clean=m.mean(), size_blob=mb.mean(), true_clean=d(m, vote), true_blob=d(mb, vote)))
    return rows


if __name__ == "__main__":
    T1 = json.load(open(f"{REPO}/data/_work/overnight/t1/split.json")); cs = sorted(c for c, v in T1.items() if v["dataset"] == "pla" and v["part"] in ("loop", "sealed"))
    with Pool(8) as p: D = pd.DataFrame([r for rs in p.map(run, cs) for r in rs])
    out = ["# E20: does the placenta reference see a smooth blob in the wrong place? (one mask; 16 volumes x 10 given masks; blob centred in vote background)", ""]
    for sh, g in D.groupby("share"):
        out.append(f"- blob of {sh:.0%} of the volume: true Dice drops by {(g.true_clean - g.true_blob).mean():.3f} on average; the reference prefers the clean mask in "
                   f"{(g.ref_clean > g.ref_blob).mean():.0%} of masks (mean drop {(g.ref_clean - g.ref_blob).mean():.3f}); size prefers it in {(g.size_clean > g.size_blob).mean():.0%} (it rewards the blob)")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e20.md"), "w").write(txt); print(txt)
