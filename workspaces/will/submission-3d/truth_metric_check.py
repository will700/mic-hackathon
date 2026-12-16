# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs"]
# ///
"""Does our 3D order score depend on HOW the true quality of a mask is measured?   usage: uv run truth_metric_check.py -> truth_metric_report.md

The organisers do not say which measure gives their true ranking. We have used Dice with the real label. Here, on the 7 labelled volumes,
the true quality of every given mask is measured six ways, and judge version 5's order (cached by make_csv.py) is scored against each:
Dice, IoU, precision, recall, surface Dice (share of the two surfaces within 1 voxel of each other; placenta on the half-size grid),
object F1 (pieces of the label found, and pieces of the mask that are real; a piece counts when half of it is covered).
"""
import glob, json, os, sys
import numpy as np, scipy.ndimage as ndi, tifffile
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../..")); WK = f"{REPO}/data/_work/submission-3d"
sys.path.insert(0, HERE); from make_csv import DS
M = ["Dice", "IoU", "precision", "recall", "surface Dice", "object F1"]


def rank(v):
    v = np.asarray(v, float); o = np.argsort(v); r = np.empty(len(v)); r[o] = np.arange(len(v))
    for x in np.unique(v): r[v == x] = r[v == x].mean()
    return r


def spear(a, b): return float(np.corrcoef(rank(a), rank(b))[0, 1]) if np.std(a) > 0 and np.std(b) > 0 else float("nan")


def surface(a): return a & ~ndi.binary_erosion(a)


def measures(m, g, gs, gd, gl, gn, gsize):
    tp = (m & g).sum(); ms = surface(m); md = ndi.distance_transform_edt(~ms)
    sd = ((gd[ms] <= 1).sum() + (md[gs] <= 1).sum()) / max(ms.sum() + gs.sum(), 1)
    found = (np.bincount(gl[m], minlength=gn + 1)[1:] >= 0.5 * gsize).sum() / max(gn, 1)            # label pieces at least half covered
    ml, mn = ndi.label(m); msize = np.bincount(ml.ravel(), minlength=mn + 1)[1:]
    real = (np.bincount(ml[g], minlength=mn + 1)[1:] >= 0.5 * msize).sum() / max(mn, 1)             # mask pieces at least half inside the label
    return [2 * tp / (m.sum() + g.sum()), tp / (m | g).sum(), tp / max(m.sum(), 1), tp / g.sum(), sd, 2 * found * real / max(found + real, 1e-9)]


out = ["# Does the 3D order score depend on how true quality is measured? (`truth_metric_check.py`)", "",
       "Judge version 5's order of the given masks, scored against six ways of measuring each mask's true quality with the real label.", ""]
allrows = {}
for ds, (root, _) in DS.items():
    rows = []
    for gp in sorted(glob.glob(f"{root}/sample_groundtruth/*_gt.tif*")):
        c = os.path.basename(gp).split("_gt")[0]; r = json.load(open(f"{WK}/scores/{c}.json")); g = tifffile.imread(gp) > 0
        half = ds == "placenta"; cut = (lambda a: np.ascontiguousarray(a[::2, ::2, ::2])) if half else (lambda a: a)
        g = cut(g); gs = surface(g); gd = ndi.distance_transform_edt(~gs); gl, gn = ndi.label(g); gsize = np.bincount(gl.ravel(), minlength=gn + 1)[1:]
        Q = np.array([measures(cut(tifffile.imread(f"{root}/segmentations/{f}") > 0), g, gs, gd, gl, gn, gsize) for f in r["files"]]); j = np.array(r["judge"])
        rows.append(dict(c=c, order=[spear(j, Q[:, k]) for k in range(len(M))], vs_dice=[spear(Q[:, 0], Q[:, k]) for k in range(len(M))],
                         best=[bool(np.isclose(Q[j.argmax(), k], Q[:, k].max())) for k in range(len(M))], same_best=[int(Q[:, k].argmax() == Q[:, 0].argmax()) for k in range(len(M))]))
        print(c, [round(x, 2) for x in rows[-1]["order"]], flush=True)
    allrows[ds] = rows
    out += [f"## {ds}: {len(rows)} labelled volumes", "", "| True quality measured by | Judge's order against it (each volume) | Mean | Judge's first pick is the best by this measure | Same order as Dice gives | Same best mask as Dice |", "|---|---|---|---|---|---|"]
    for k, name in enumerate(M):
        o = [r["order"][k] for r in rows]
        out.append(f"| {name} | {', '.join(f'{x:.2f}' for x in o)} | **{np.nanmean(o):.2f}** | {sum(r['best'][k] for r in rows)} of {len(rows)} | {np.nanmean([r['vs_dice'][k] for r in rows]):.2f} | {sum(r['same_best'][k] for r in rows)} of {len(rows)} |")
    out.append("")
json.dump(allrows, open(f"{WK}/truth_metric.json", "w"))
open(f"{HERE}/truth_metric_report.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
