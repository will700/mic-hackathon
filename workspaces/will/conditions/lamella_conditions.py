# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "joblib"]
# ///
"""Which image conditions make the lamella models wrong? (Fred's 'shadows' finding, generalised.)

For every dev image and each model mask, error = model label != proofread label. Pixels are grouped by the proofread
material (so a hard material is not mistaken for a hard condition) and then by local image conditions:
  bright    local mean grey (sigma 4)             low = shadow, high = glow / charging
  contrast  local std (sigma 4)                   low = flat / washed out
  curtain   share of gradient energy across x     high = vertical milling stripes (curtaining)
  noise     high-pass residual std (sigma 1 vs 3) high = noisy / grainy
  satur     raw pixel at the image's min or max   clipped
  edgedist  distance to the image frame (px)
  bnddist   distance to the nearest proofread border (px)  small = border jitter
  ypos/xpos position relative to the proofread lamella's bounding box
Deciles are taken per image, inside one material, so 'darkest 10% of this image's lamella' is a shadow whatever the
image's exposure. Interior-only results (more than 15 px from any proofread border) separate appearance errors from
border jitter. Dev images only; the key is read to know which slot is proofread / which model.

Usage: uv run lamella_conditions.py [-j 32]  -> data/_work/conditions/lamella.json + results_lamella.md
"""
import csv, json, sys
from pathlib import Path
import numpy as np, tifffile
from scipy import ndimage as ndi
from joblib import Parallel, delayed

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
LAM = ROOT / "data" / "fibsem"
OUT = ROOT / "data" / "_work" / "conditions"; OUT.mkdir(parents=True, exist_ok=True)
HERE = Path(__file__).resolve().parent
SPLIT = json.load(open(ROOT / "shared" / "splits" / "lamella_split.json"))
DEV = sorted(SPLIT["dev"])
SEQ = {i: c["cluster_id"] for c in SPLIT["clusters"] for i in c["ids"]}
ROWS = {r["image_id"]: r for r in csv.DictReader(open(LAM / "data.csv"))}
KEY = {r["image_id"]: r for r in csv.DictReader(open(LAM / "key.csv"))}
MAT = {1: "Pt", 2: "lamella", 3: "cracks", 4: "vacuum", 0: "background"}
MODELS = ("model_1", "model_2", "model_3")
FEATS = ("bright", "contrast", "curtain", "noise", "edgedist", "bnddist", "ypos", "xpos")
NB = 10


def features(raw, P):
    a = raw.astype(np.float32)
    lo, hi = np.percentile(a, [1, 99]); img = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
    m = ndi.gaussian_filter(img, 4)
    sd = np.sqrt(np.maximum(ndi.gaussian_filter(img ** 2, 4) - m ** 2, 0))
    g = ndi.gaussian_filter(img, 1)
    gx, gy = ndi.sobel(g, 1), ndi.sobel(g, 0)
    ex, ey = ndi.gaussian_filter(gx ** 2, 6), ndi.gaussian_filter(gy ** 2, 6)
    curtain = ex / (ex + ey + 1e-9)
    hp = ndi.gaussian_filter(img, 1) - ndi.gaussian_filter(img, 3)
    noise = np.sqrt(ndi.gaussian_filter(hp ** 2, 4))
    H, W = img.shape
    yy, xx = np.mgrid[:H, :W]
    edgedist = np.minimum.reduce([yy, xx, H - 1 - yy, W - 1 - xx]).astype(np.float32)
    border = np.zeros_like(P, bool)
    border[:-1] |= P[:-1] != P[1:]; border[1:] |= P[:-1] != P[1:]
    border[:, :-1] |= P[:, :-1] != P[:, 1:]; border[:, 1:] |= P[:, :-1] != P[:, 1:]
    bnddist = ndi.distance_transform_edt(~border).astype(np.float32)
    ys, xs = np.nonzero(P == 2)
    if len(ys):
        y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
        ypos = (yy - y0) / max(y1 - y0, 1); xpos = (xx - x0) / max(x1 - x0, 1)
    else:
        ypos = yy / H; xpos = xx / W
    sat = (a <= a.min()) | (a >= a.max())
    return dict(bright=m, contrast=sd, curtain=curtain, noise=noise, edgedist=edgedist, bnddist=bnddist,
                ypos=ypos.astype(np.float32), xpos=xpos.astype(np.float32)), sat


def one(i):
    r, k = ROWS[i], KEY[i]
    slot = {v: s for s, v in k.items() if s in "ABCD"}
    raw = tifffile.imread(LAM / r["image"]); raw = raw[..., 0] if raw.ndim == 3 else raw
    P = tifffile.imread(LAM / r[f"label_{slot['proofread']}"]).astype(np.uint8)
    Ms = {m: tifffile.imread(LAM / r[f"label_{slot[m]}"]).astype(np.uint8) for m in MODELS}
    F, sat = features(raw, P)
    interior = F["bnddist"] > 15
    out = {"id": i, "seq": SEQ[i], "bits": int(raw.dtype.itemsize * 8), "mat": {}}
    a = raw.astype(np.float32); lo, hi = np.percentile(a, [1, 99]); img = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
    st = {}
    for c in (1, 2, 4):
        v = img[(P == c) & interior]
        st[MAT[c]] = (float(v.mean()), float(v.std())) if v.size > 500 else None
    def sep(a_, b_):
        return None if st[a_] is None or st[b_] is None else abs(st[a_][0] - st[b_][0]) / (np.hypot(st[a_][1], st[b_][1]) + 1e-6)
    lam = (P == 2) & interior
    out["img"] = {"sep_lam_vac": sep("lamella", "vacuum"), "sep_lam_pt": sep("lamella", "Pt"),
                  "lam_grey": st["lamella"][0] if st["lamella"] else None,
                  "vac_grey": st["vacuum"][0] if st["vacuum"] else None,
                  "noise": float(np.median(F["noise"])), "curtain_lam": float(F["curtain"][lam].mean()) if lam.any() else None,
                  "lam_grey_spread": float(np.std(F["bright"][lam])) if lam.any() else None,
                  "lam_area": float((P == 2).mean()), "crack_area": float((P == 3).mean()),
                  "sat": float(sat.mean()), "raw_range": float(hi - lo)}
    out["err"] = {m: float((Ms[m] != P).mean()) for m in MODELS}
    for c in (0, 1, 2, 3, 4):
        sel = P == c
        n = int(sel.sum())
        if n < 500: continue
        d = {"n": n, "sat_n": int((sel & sat).sum())}
        for m in MODELS:
            err = Ms[m] != P
            e = err[sel]
            dm = {"err": float(e.mean()), "err_int": float(err[sel & interior].mean()) if (sel & interior).any() else None,
                  "sat_err": float(err[sel & sat].mean()) if (sel & sat).sum() > 50 else None,
                  "to": np.bincount(Ms[m][sel & err], minlength=5).tolist()}
            for f in FEATS:
                v = F[f][sel]
                # per-image deciles inside this material (edgedist/bnddist/pos: fixed bins instead)
                if f in ("edgedist",):
                    edges = np.array([0, 10, 25, 50, 100, 200, 1e9])
                elif f == "bnddist":
                    edges = np.array([0, 1.5, 3, 5, 10, 20, 50, 1e9])
                elif f in ("ypos", "xpos"):
                    edges = np.array([-1e9, -0.5, -0.1, 0, 0.1, 0.25, 0.5, 0.75, 0.9, 1, 1.1, 1.5, 1e9])
                else:
                    edges = np.quantile(v, np.linspace(0, 1, NB + 1)); edges[-1] += 1e-6
                b = np.clip(np.searchsorted(edges, v, side="right") - 1, 0, len(edges) - 2)
                cnt = np.bincount(b, minlength=len(edges) - 1)
                ec = np.bincount(b, weights=e, minlength=len(edges) - 1)
                # interior-only version
                vi = interior[sel]
                cnti = np.bincount(b[vi], minlength=len(edges) - 1)
                eci = np.bincount(b[vi], weights=e[vi], minlength=len(edges) - 1)
                dm[f] = {"n": cnt.tolist(), "e": ec.tolist(), "ni": cnti.tolist(), "ei": eci.tolist()}
            d[m] = dm
        out["mat"][MAT[c]] = d
    return out


if __name__ == "__main__":
    j = int(sys.argv[sys.argv.index("-j") + 1]) if "-j" in sys.argv else 16
    res = Parallel(n_jobs=j, verbose=5)(delayed(one)(i) for i in DEV)
    json.dump(res, open(OUT / "lamella.json", "w"))
    print("wrote", OUT / "lamella.json")
