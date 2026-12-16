# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "pandas", "tabulate", "tifffile", "imagecodecs", "pillow", "scikit-learn", "scikit-image"]
# ///
"""Do the sure places still repair as much, now that each place has one answer? The test of ../review-order, with the app's places before and after.
Before: everything marked that touches is one place. After: apart() in the app. Same images, same judge (version 5), same way to fill a place as correct.py.
Run from the repo root: uv run workspaces/yoel/one-answer/gains.py   (some minutes)"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "review-order"))
import places as P
from places import DEEP, FLAT, OBJECTS, R, SLICES, SUSPECT, overnight_judge, readers, shrink
from mask_inbox.judging import apart, smooth
import eval as E
LOW = 30  # smallest place looked at here. The app's own limit is chosen from the table


def one(job):
    object, setup, id, path, masks, truth = job
    img, spacing = readers.image(path); names = OBJECTS[object]["classes"]; K = len(names)
    ms = [readers.mask(p, s, img.shape, names) for s, p in masks]; t = readers.mask(truth, "truth", img.shape, names)
    said = overnight_judge(img, ms, object, spacing); cube = lambda a: a if img.ndim == 3 else a[None]
    Z, Y, X = cube(img).shape; fz, f = -(-Z // SLICES), max(1, -(-max(Y, X) // (DEEP if img.ndim == 3 else FLAT)))
    how = "any" if OBJECTS[object].get("thin") else "most"; i = int(np.argmax([m["rank_score"] for m in said["masks"]]))
    mp = cube(np.asarray(said["masks"][i]["map"])); raw = mp >= SUSPECT; m, t = cube(ms[i]), cube(t)
    bad, small = shrink(raw, fz, f, how).astype(bool), np.stack([shrink(cube(a), fz, f, how) for a in ms]); rows = []
    for least in (("before", 60), ("after", 60), ("after", 100), ("after", 150), ("after", 200), ("after", 300), ("smooth", 200))[-1 if "--smooth" in sys.argv else 0:]:
        lab, n = ndi.label(bad, np.ones((3, 3, 3))) if least[0] == "before" else apart(bad, small, i, least[1])
        sizes = np.bincount(lab.ravel(), minlength=n + 1)
        for k, box in enumerate(ndi.find_objects(lab), 1):
            if sizes[k] < least[1]: continue
            box = tuple(slice(max(0, s.start - 1), s.stop + 1) for s in box); L = lab[box]; here = L == k
            near = here | (ndi.binary_dilation(here, np.ones((1, 3, 3))) & (L == 0)) if img.ndim == 2 else here
            at = tuple(slice(s.start * q, min(e, s.stop * q)) for s, q, e in zip(box, (fz, f, f), (Z, Y, X)))
            grow = lambda a: a.repeat(fz, 0).repeat(f, 1).repeat(f, 2)[:at[0].stop - at[0].start, :at[1].stop - at[1].start, :at[2].stop - at[2].start]
            region, core = grow(near) & raw[at], grow(here) & raw[at]
            if least[0] == "smooth" and img.ndim == 2:  # as places() does now, after it has found them
                wide = tuple(slice(max(0, s.start - 4), s.stop + 4) for s in box[1:]); own = int(np.bincount(small[i][box][here]).argmax()); big = (lab[0][wide] > 0) & (sizes[lab[0][wide]] >= least[1]) & (lab[0][wide] != k)
                full = np.zeros(bad.shape[1:], bool); full[wide] = smooth(lab[0][wide] == k, small[i][0][wide] == own, np.zeros_like(big), big, least[1])
                box, here = (slice(0, 1), *(slice(max(0, s.start - 5), s.stop + 5) for s in box[1:])), None; at = tuple(slice(s.start * q, min(e, s.stop * q)) for s, q, e in zip(box, (fz, f, f), (Z, Y, X))); part = full[None][box]
                ring = part | ndi.binary_dilation(part, np.ones((1, 3, 3))) & (lab[box] == 0); core = grow(part) & raw[at]; region = grow(ring) & raw[at] | grow(part & ~bad[box]); here = part
            b, a = t[at][region], m[at][region]; true, before = np.bincount(b, minlength=K), int((a != b).sum())
            by = [int(np.bincount(s[box][here]).argmax()) for s in small]; others = by[:i] + by[i + 1:]; most = max(others, key=others.count)
            agree = most if most != by[i] and others.count(most) * 2 > len(others) else by[i]
            rows.append(dict(places=f"{least[0]}, {least[1]}", object=object, case=id, verdict=said["verdict"]["balanced"], size=int(sizes[k]), sure=float(mp[at][core].mean()), wrong=int((m != t).sum()), pixels=m.size,
                             pure=true.max() / max(b.size, 1), real=bool((m[at][core] != t[at][core]).mean() > .5), perfect=0 if true.argmax() == by[i] else before - (b.size - true.max()), nobody=0 if agree == by[i] else int(before - (b.size - true[agree]))))
    return rows


def main():
    out = R / "data/_work/one_answer"; out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(5) as ex: d = pd.DataFrame([r for a in ex.map(one, [j for j in P.jobs() if not j[1].startswith("4")]) for r in a])
    d.to_csv(out / "gains.csv", index=False, float_format="%.6g")
    for object in ("lamella", "vesicle", "placenta"):
        V = d[(d.object == object) & ((d.verdict == "review") | (object != "lamella"))]; one_ = V.groupby("case").first(); bad = (1 - one_.wrong / one_.pixels) < E.CUT; rows = {}
        for name, x in V.groupby("places", sort=False):
            for which, y in ((f"{name}, sure", x[x.sure > .75]), (f"{name}, all", x)):
                def fixed(col, z=y): return z.groupby("case")[col].sum().reindex(one_.index).fillna(0)
                fine = lambda g: (1 - (one_.wrong - g) / one_.pixels) >= E.CUT; g, h = fixed("perfect"), fixed("nobody"); first = fixed("perfect", y.assign(s=y["size"]).sort_values("s", ascending=False).groupby("case").head(1))
                rows[which] = {"places": len(y), "most in one image": y.groupby("case").size().max(), "median size": y["size"].median(), "one material (pure over 90%)": E.pct((y.pure > .9).mean()), "real mistakes": E.pct(y.real.mean()),
                               "wrong pixels fixed, perfect": E.pct(g.sum() / one_.wrong.sum()), "after 1 place": E.pct(first.sum() / one_.wrong.sum()), "bad made fine": f"{(fine(g) & bad).sum()} of {bad.sum()}", "fine spoiled": int((~fine(g) & ~bad).sum()),
                               "nobody asked": f"{E.pct(h.sum() / one_.wrong.sum())}, {(fine(h) & bad).sum()} fine", "images with one": y.case.nunique()}
        print(f"\n### {object}, {len(one_)} images\n\n" + pd.DataFrame(rows).T.to_markdown())


if __name__ == "__main__": main()
