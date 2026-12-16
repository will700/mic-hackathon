# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "pandas", "tifffile", "imagecodecs", "pillow", "scikit-learn", "scikit-image"]
# ///
"""For every place on the best mask: what each possible answer would fix (wrong pixels before minus after), as the app corrects a mask.
Also draws the pictures for the simulated experts (places of lamella images in Review). Plan: PLAN.md.
Run from the repo root: uv run workspaces/yoel/review-order/gains.py"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import places as P
from places import R, OBJECTS, readers, shrink, overnight_judge, DEEP, FLAT, LEAST, SLICES, SUSPECT
OUT = R / "data/_work/review_order"; PIC = OUT / "pictures"
APP = "--app" in sys.argv   # the judge the app ships now, instead of version 5 (used for EVAL.md). Writes gains_app.csv and no pictures
if APP: from mask_inbox.judge import built_in_judge as overnight_judge

def one(job):
    object, setup, id, path, masks, truth = job
    img, spacing = readers.image(path); names = OBJECTS[object]["classes"]; K = len(names)
    ms = [readers.mask(p, s, img.shape, names) for s, p in masks]; t = readers.mask(truth, "truth", img.shape, names)
    said = overnight_judge(img, ms, object, spacing); verdict = said["verdict"]["balanced"]
    cube = lambda a: a if img.ndim == 3 else a[None]
    Z, Y, X = cube(img).shape; fz, f = -(-Z // SLICES), max(1, -(-max(Y, X) // (DEEP if img.ndim == 3 else FLAT)))
    how = "any" if OBJECTS[object].get("thin") else "most"
    best = int(np.argmax([m["rank_score"] for m in said["masks"]])); t, rows = cube(t), []
    for i in range(len(ms)) if APP else [best]:
        mp = cube(np.asarray(said["masks"][i]["map"])); raw = mp >= SUSPECT; m = cube(ms[i])
        lab, n = ndi.label(shrink(raw, fz, f, how).astype(bool), np.ones((3, 3, 3)))
        small = [shrink(cube(a), fz, f, how) for a in ms]; sizes = np.bincount(lab.ravel(), minlength=n + 1)
        flat = img.ndim == 2
        boxes = ndi.find_objects(lab)
        for k in np.flatnonzero(sizes >= LEAST):
            if not k: continue
            box = tuple(slice(max(0, s.start - 1), s.stop + 1) for s in boxes[k - 1]); L = lab[box]; here = L == k
            near = here | (ndi.binary_dilation(here, np.ones((1, 3, 3))) & (L == 0)) if flat else here   # as correct.py: one display pixel further out
            at = (slice(box[0].start * fz, min(Z, box[0].stop * fz)), slice(box[1].start * f, min(Y, box[1].stop * f)), slice(box[2].start * f, min(X, box[2].stop * f)))
            grow = lambda a: a.repeat(fz, 0).repeat(f, 1).repeat(f, 2)[:at[0].stop - at[0].start, :at[1].stop - at[1].start, :at[2].stop - at[2].start]
            region, core = grow(near) & raw[at], grow(here) & raw[at]
            a, b = m[at][region], t[at][region]; before = int((a != b).sum()); true = np.bincount(b, minlength=K)
            by = [int(np.bincount(s[box][here]).argmax()) for s in small]; others = by[:i] + by[i + 1:]; most = max(others, key=others.count)
            c = boxes[k - 1]
            rows.append(dict(source=masks[i][0], best=i == best, object=object, setup=setup, case=id, verdict=verdict, k=int(k), size=int(sizes[k]), sure=float(mp[at][core].mean()), real=bool((m[at][core] != t[at][core]).mean() > .5),
                             says=by[i], others=most if most != by[i] and others.count(most) * 2 > len(others) else -1, true=int(true.argmax()), pixels=m.size, wrong=int((m != t).sum()), quality=said["masks"][i]["quality"],
                             marked=float(raw.mean()), z=c[0].start, y0=c[1].start, y1=c[1].stop, x0=c[2].start, x1=c[2].stop, **{f"g{j}": int(before - (b.size - true[j])) if j < K else 0 for j in range(5)}))
    if object == "lamella" and setup.startswith("3") and verdict == "review" and not APP:
        g = shrink(cube(img), fz, f, "mean")[0]; lo, hi = np.percentile(g, (.5, 99.5)); g = (np.clip((g - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)
        for r in rows: picture(g, lab[0] == r["k"], r, PIC / f"{id}_{r['k']}.png")
    if object == "lamella" and setup.startswith("3") and id in EXAMPLES:  # what a trained person knows already: what each material looks like
        g = shrink(cube(img), fz, f, "mean")[0]; lo, hi = np.percentile(g, (.5, 99.5)); g = np.repeat((np.clip((g - lo) / (hi - lo), 0, 1) * 255)[..., None], 3, 2)
        T = shrink(t, fz, f, "most")[0]; col = np.array([[90, 90, 90], [245, 166, 35], [46, 158, 79], [229, 56, 59], [242, 210, 27]])
        Image.fromarray(np.hstack([g, .55 * g + .45 * col[T]]).astype(np.uint8)).save(OUT / f"example_{id}.png")
    return rows

def picture(g, region, r, to, S=420):
    """Whole image with a box | close-up, nothing drawn | the same close-up with the place outlined."""
    H, W = g.shape; h, w = r["y1"] - r["y0"], r["x1"] - r["x0"]; side = min(max(int(max(h, w) * 1.8), 90), max(H, W)); cy, cx = (r["y0"] + r["y1"]) // 2, (r["x0"] + r["x1"]) // 2
    y, x = [int(np.clip(c - side // 2, 0, max(0, n - side))) for c, n in ((cy, H), (cx, W))]
    crop = Image.fromarray(g).crop((x, y, x + side, y + side)).resize((S, S), Image.LANCZOS).convert("RGB")
    edge = np.asarray(Image.fromarray(region).crop((x, y, x + side, y + side)).resize((S, S), Image.NEAREST)); ring = ndi.binary_dilation(edge, iterations=3) & ~ndi.binary_dilation(edge, iterations=1)
    lit = np.asarray(crop).copy(); lit[ring] = [255, 40, 200]
    whole = Image.fromarray(g).convert("RGB"); s = S / max(H, W); whole = whole.resize((round(W * s), round(H * s)), Image.LANCZOS); ImageDraw.Draw(whole).rectangle([x * s, y * s, (x + side) * s - 1, (y + side) * s - 1], outline=(255, 40, 200), width=2)
    out = Image.new("RGB", (3 * S + 20, S), "white"); out.paste(whole, (0, 0)); out.paste(crop, (S + 10, 0)); out.paste(Image.fromarray(lit), (2 * S + 20, 0)); to.parent.mkdir(parents=True, exist_ok=True); out.save(to)

# Example images for the experts: accepted by the judge, with a crack or platinum, from sequences that have no image in Review (picked by pick_examples)
EX = OUT / "examples.json"; EXAMPLES = set(json.loads(EX.read_text())) if EX.exists() else set()
if __name__ == "__main__":
    J = [j for j in P.jobs() if not j[1].startswith("4") and not (APP and j[0] != "lamella")]
    with ProcessPoolExecutor(2 if APP else 6) as ex: rows = [r for a in ex.map(one, J) for r in a]
    d = pd.DataFrame(rows); d.to_csv(OUT / ("gains_app.csv" if APP else "gains.csv"), index=False, float_format="%.6g"); print(len(d), "places;", d[(d.object == "lamella") & (d.verdict == "review")].shape[0], "lamella places in Review")
