# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pillow"]
# ///
"""Example pictures for the explorer's Results tab, written to shared/explorer/web/results/.
Lamella: dev images only; the key is read only to say which candidate is the proofread one.
Run from the repo root: uv run workspaces/will/results-figs/make_figs.py"""
import csv, json
from pathlib import Path
import numpy as np, tifffile
from PIL import Image
from scipy import ndimage as ndi

import os; PICK = int(os.environ.get("PICK", 0)); R = Path.cwd(); OUT = R / "shared/explorer/web/results"; OUT.mkdir(parents=True, exist_ok=True)
TRUTH = (47, 107, 255)

def hexrgb(s): return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
LAM = {1: hexrgb("#f5a623"), 2: hexrgb("#2e9e4f"), 3: hexrgb("#e5383b"), 4: hexrgb("#f2d21b")}

def norm(a):
    lo, hi = np.percentile(a, [1, 99]); return np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)

def grey(a): return np.repeat((norm(a) * 255).astype(np.uint8)[..., None], 3, -1)

def tint(rgb, mask, col, alpha=.45):
    o = rgb.astype(np.float32); o[mask] = o[mask] * (1 - alpha) + np.array(col) * alpha; return o.astype(np.uint8)

def outline(rgb, mask, col, w=1):
    e = mask & ~ndi.binary_erosion(mask, iterations=w); o = rgb.copy(); o[e] = col; return o

def save(name, rgb, scale=1):
    im = Image.fromarray(rgb)
    if scale != 1: im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    im.save(OUT / f"{name}.webp", quality=82); print(name, im.size, (OUT / f"{name}.webp").stat().st_size // 1024, "kB")

# ------------------------------------------------------------------ lamella
def lamella():
    D = R / "data/fibsem"
    rows = {r["image_id"]: r for r in csv.DictReader(open(D / "data.csv"))}
    key = {r["image_id"]: r for r in csv.DictReader(open(D / "key.csv"))}
    dev = json.load(open(R / "shared/splits/lamella_split.json"))["dev"]
    cands = []
    for i in dev:
        r = rows[i]; a = tifffile.imread(D / r["image"]); a = (a[..., 0] if a.ndim == 3 else a).astype(np.float32)
        a = norm(a)[::2, ::2]; L = np.stack([tifffile.imread(D / r["label_" + s])[::2, ::2] for s in "ABCD"])
        who = [key[i][s] for s in "ABCD"]; m = ndi.gaussian_filter(a, 3)
        agree = (L == L[:1]).all(0); dis = ~agree
        mu = {k: (m[agree & (L[0] == k)].mean(), m[agree & (L[0] == k)].std() + 1e-3) for k in range(5) if (agree & (L[0] == k)).sum() > 50}
        fit = []
        for l in L:
            s = [(-0.5 * ((m[dis & (l == k)] - mu[k][0]) / mu[k][1]) ** 2 - np.log(mu[k][1])) for k in np.unique(l[dis]) if k in mu]
            fit.append(float(np.concatenate(s).mean()) if s else -9)
        ag = [np.mean([(l == o).mean() for j, o in enumerate(L) if j != q]) for q, l in enumerate(L)]
        p = who.index("proofread"); f, g = int(np.argmax(fit)), int(np.argmax(ag))
        if f != p or g == p: continue
        diff = L[g] != L[p]; lab, n = ndi.label(diff)
        if not n: continue
        sz = np.bincount(lab.ravel()); sz[0] = 0; b = sz.argmax()
        cands.append((sz[b], i, a, L, p, g, lab == b))
    cands.sort(key=lambda c: -c[0])
    for c in cands[:6]: print("cand", c[1], c[0], "agree says", np.bincount(c[3][c[5]][c[6]]).argmax(), "proof says", np.bincount(c[3][c[4]][c[6]]).argmax())
    _, i, a, L, p, g, blob = cands[PICK]; print("lamella example", i, "blob px", _)
    ys, xs = np.nonzero(blob); H, W = a.shape; pad = 45
    sl = (slice(max(ys.min() - pad, 0), min(ys.max() + pad, H)), slice(max(xs.min() - pad, 0), min(xs.max() + pad, W)))
    base = grey(a[sl])
    def paint(l):
        o = base
        for k, c in LAM.items(): o = tint(o, l[sl] == k, c, .5)
        return o
    ring = ndi.binary_dilation(blob, iterations=3)[sl]
    box = lambda o: outline(o, ring, (255, 255, 255), 2)
    save("lamella_image", box(base), 2); save("lamella_agree", box(paint(L[g])), 2); save("lamella_fit", box(paint(L[p])), 2)
    # Worked example for "what is a technique": three techniques score each of this image's 4 candidates.
    m = ndi.gaussian_filter(a, 3); agree = (L == L[:1]).all(0); dis = ~agree
    mu = {k: (m[agree & (L[0] == k)].mean(), m[agree & (L[0] == k)].std() + 1e-3) for k in range(5) if (agree & (L[0] == k)).sum() > 50}
    key = {r["image_id"]: r for r in csv.DictReader(open(R / "data/fibsem/key.csv"))}[i]
    ex = []
    for q, l in enumerate(L):
        fit = np.concatenate([(-0.5 * ((m[dis & (l == k)] - mu[k][0]) / mu[k][1]) ** 2 - np.log(mu[k][1])) for k in np.unique(l[dis]) if k in mu]).mean()
        ag = np.mean([(l == o).mean() for j, o in enumerate(L) if j != q])
        pieces = sum(ndi.label(l == k)[1] for k in range(1, 5))
        save(f"tech_c{q}", box(paint(l)), 1)
        ex.append(dict(img=f"tech_c{q}", slot="ABCD"[q], who=key["ABCD"[q]], fit=round(float(fit), 2), agree=round(float(ag) * 100, 2), pieces=int(pieces)))
    (OUT / "example.json").write_text(json.dumps(dict(image=i, candidates=ex), indent=1)); print(ex)
    return i

# ------------------------------------------------------------------ vesicles
def vesicles():
    D = R / "data/cryoet/CryoET_Synaptic_Vesicle"; case = "CryoET008"
    rows = [r for r in csv.DictReader(open(R / "workspaces/will/sweep-vesicles/results/gt_rows.csv")) if r["case"] == case and r["kind"] == "real"]
    preds = sorted((D / "segmentations").glob(f"{case}_pred_*.tif"))
    img = tifffile.imread(D / "image" / f"{case}.tiff"); gt = tifffile.imread(D / "sample_groundtruth" / f"{case}_gt.tiff") > 0
    z = int(np.argmax(gt.sum((1, 2)))); P = [tifffile.imread(p)[z] > 0 for p in preds]
    ys, xs = np.nonzero(gt[z]); cy, cx = int(np.median(ys)), int(np.median(xs)); S = 150
    sl = (slice(max(cy - S // 2, 0), max(cy - S // 2, 0) + S), slice(max(cx - S // 2, 0), max(cx - S // 2, 0) + S))
    base = grey(ndi.gaussian_filter(img[z].astype(np.float32), 1))[sl]
    by = {r["damage"]: int(r["slot"]) for r in rows}; print("vesicle kinds", by)
    save("ves_image", base, 2); save("ves_truth", tint(base, gt[z][sl], TRUTH, .7), 2)
    orange, green = hexrgb("#e8590c"), hexrgb("#12a150")
    if "subset" in by: save("ves_thin", tint(base, P[by["subset"]][sl], orange, .7), 2)
    if "superset" in by: save("ves_thick", tint(base, P[by["superset"]][sl], orange, .7), 2)
    votes = np.sum([p[sl] for p in P], 0)
    heat = base.astype(np.float32)
    for v in range(1, 9): heat = tint(heat.astype(np.uint8), votes == v, (255, int(255 * (1 - v / 8)), 0), .25 + .6 * v / 8).astype(np.float32)
    save("ves_votes", heat.astype(np.uint8), 2)

# ------------------------------------------------------------------ placenta
def placenta():
    D = R / "data/placenta/Hackathon"; case = "WL011"; z = 256
    img = tifffile.imread(D / "image" / f"{case}.tif", key=z)
    gt = tifffile.imread(D / "sample_groundtruth" / f"{case}_gt.tif", key=z) > 0
    P = np.stack([tifffile.imread(p, key=z) > 0 for p in sorted((D / "segmentations").glob(f"{case}_pred_*.tif"))])
    v = P.sum(0); s = (slice(None, None, 2), slice(None, None, 2)); base = grey(img.astype(np.float32))[s]
    save("pla_image", base); save("pla_truth", tint(base, gt[s], TRUTH, .55))
    c, miss = hexrgb("#e8590c"), (230, 30, 30)
    for t, name in ((6, "pla_strict"), (3, "pla_loose")):
        m = (v >= t)[s]; save(name, tint(tint(base, m, c, .45), gt[s] & ~m, miss, .85))
    for t in (3, 6):
        m = v >= t; print(f"placenta vote>={t}: dice to truth on this slice {2 * (m & gt).sum() / (m.sum() + gt.sum()):.3f}")

# ------------------------------------------------------------------ lamella, one material at a time
def per_material(i="img_0155", c=4):
    """Edge map with model_3's and the proofread vacuum border: model_3's runs through flat grey, the proofread one on
    the edge. Key read only to say which mask is which."""
    import sys; sys.path.insert(0, str(R / "workspaces/will/per-class")); import per_class as P
    key = {r["image_id"]: r for r in csv.DictReader(open(R / "data/fibsem/key.csv"))}[i]
    img, labs = P.load(i); g = P.grad(img)
    m3, pr = (labs[next(s for s in "ABCD" if key[s] == w)] for w in ("model_3", "proofread"))
    sc = {w: float(g[P.border(l, c, 1)].mean()) for w, l in (("model_3", m3), ("proofread", pr))}
    k = 2; sl = (slice(None, None, k), slice(None, None, k))                  # whole image at half size
    base = grey(img)[sl]; e = np.clip(ndi.gaussian_filter(g, 1.5) / np.percentile(g, 99.5), 0, 1)
    edge = np.repeat((e * 255).astype(np.uint8)[..., None], 3, -1)[sl]
    def bd(o, l, col): o = o.copy(); o[ndi.binary_dilation(P.border(l, c, 1), iterations=2)[sl]] = col; return o
    im = base
    save("mat_image", im); save("mat_model3", bd(edge, m3, hexrgb("#e8590c"))); save("mat_proof", bd(edge, pr, TRUTH))
    print("per-material example", i, {k: round(v, 3) for k, v in sc.items()}, "crop", base.shape)
    (OUT / "mat_example.json").write_text(json.dumps(dict(image=i, material="vacuum", edges={k: round(v, 3) for k, v in sc.items()})))

if __name__ == "__main__":
    import sys
    if "lamella" in sys.argv: lamella()
    elif "per_material" in sys.argv: per_material()
    else: lamella(); vesicles(); placenta(); per_material()
