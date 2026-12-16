# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs"]
# ///
"""Does our 3D order score depend on HOW the true quality of a mask is measured?   usage: uv run truth_metric_check.py -> truth_metric_report.md

The organisers do not say which measure gives their true ranking. We have used Dice with the real label. Here, on the 7 labelled volumes,
the true quality of every given mask is measured with overlap, boundary and instance metrics, and both the draft CSV row order and judge
version 5's raw score are scored against each:
- Dice, IoU, precision, recall
- surface Dice (interior surfaces only: outer cube faces excluded via border_value=True; anisotropic sampling=(2,1,1) on vesicles with 2px tol = 1 Z-slice, half-size grid 1px tol on placenta)
- -HD95 (negative 95th-percentile symmetric surface distance, same anisotropic sampling; higher = better)
- filled-vesicle Dice (vesicles only: slice-wise hole-filled shells, exposing broken rings that miss whole vesicles)
- 1-to-1 object F1 (vesicles: greedy 1-to-1 matched filled components at IoU >= 0.5; placenta: components >= 10 voxels at 50% overlap, noting placenta is one connected tree)
"""
import csv, glob, json, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, scipy.ndimage as ndi, tifffile
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../..")); WK = f"{REPO}/data/_work/submission-3d"
sys.path.insert(0, HERE); from make_csv import DS, W as SCORES_DIR


def rank(v):
    v = np.asarray(v, float); o = np.argsort(v); r = np.empty(len(v)); r[o] = np.arange(len(v))
    for x in np.unique(v): r[v == x] = r[v == x].mean()
    return r


def spear(a, b): return float(np.corrcoef(rank(a), rank(b))[0, 1]) if np.std(a) > 0 and np.std(b) > 0 else float("nan")


def surface(a):
    # border_value=True excludes artificial outer cube walls (crucial on 85%-foreground placenta)
    return a & ~ndi.binary_erosion(a, border_value=True)


def fill_vesicles(a):
    # Fill 2D membrane rings per slice to approximate solid vesicle interiors
    return np.stack([ndi.binary_fill_holes(s) for s in a], axis=0)


def instance_f1_1to1(m, g, min_vox=10, iou_thr=0.5):
    """True 1-to-1 greedy matched instance F1 on connected components >= min_vox."""
    gl, gn = ndi.label(g); ml, mn = ndi.label(m)
    gsz = np.bincount(gl.ravel(), minlength=gn + 1); msz = np.bincount(ml.ravel(), minlength=mn + 1)
    gkeep = np.flatnonzero(gsz[1:] >= min_vox) + 1; mkeep = np.flatnonzero(msz[1:] >= min_vox) + 1
    if not len(gkeep) or not len(mkeep): return 0.0
    ov = (gl > 0) & (ml > 0)
    if not ov.any(): return 0.0
    pairs = gl[ov].astype(np.int64) * (mn + 1) + ml[ov].astype(np.int64)
    u, cnt = np.unique(pairs, return_counts=True)
    gi, mi = u // (mn + 1), u % (mn + 1)
    cand = []
    for a, b, inter in zip(gi, mi, cnt):
        if gsz[a] < min_vox or msz[b] < min_vox: continue
        iou = inter / (gsz[a] + msz[b] - inter)
        if iou >= iou_thr: cand.append((iou, int(a), int(b)))
    cand.sort(reverse=True)
    used_g, used_m, tp = set(), set(), 0
    for _, a, b in cand:
        if a not in used_g and b not in used_m:
            used_g.add(a); used_m.add(b); tp += 1
    return float(2 * tp / (len(gkeep) + len(mkeep)))


def measures(m, g, gs, gd, sp, tol, g_fill=None):
    tp = int((m & g).sum()); ms = surface(m)
    if ms.any() and gs.any():
        md = ndi.distance_transform_edt(~ms, sampling=sp)
        d_mg, d_gm = gd[ms], md[gs]
        sd = float(((d_mg <= tol).sum() + (d_gm <= tol).sum()) / (ms.sum() + gs.sum()))
        hd95 = -float(np.percentile(np.concatenate([d_mg, d_gm]), 95))
    else:
        sd, hd95 = 0.0, -999.0
    base = [2 * tp / max(int(m.sum() + g.sum()), 1), tp / max(int((m | g).sum()), 1),
            tp / max(int(m.sum()), 1), tp / max(int(g.sum()), 1), sd, hd95]
    if g_fill is not None:
        mf = fill_vesicles(m); tf = int((mf & g_fill).sum())
        fdice = 2 * tf / max(int(mf.sum() + g_fill.sum()), 1)
        f1 = instance_f1_1to1(mf, g_fill, min_vox=20, iou_thr=0.5)
        return base + [fdice, f1]
    return base + [instance_f1_1to1(m, g, min_vox=10, iou_thr=0.5)]


def csv_order(ds):
    rows = [r[0] for r in csv.reader(open(f"{HERE}/{ds}_ranking_draft.csv"))][1:]
    by_vol = {}
    for name in rows:
        v = name.split("_pred_")[0]; by_vol.setdefault(v, []).append(name)
    return {v: {n: -i for i, n in enumerate(ns)} for v, ns in by_vol.items()}


def _eval_vol(args):
    ds, root, gp, co_ds, n_m = args
    is_ves = ds == "vesicle"
    sp = (2.0, 1.0, 1.0) if is_ves else (1.0, 1.0, 1.0)
    tol = 2.0 if is_ves else 1.0
    c = os.path.basename(gp).split("_gt")[0]; r = json.load(open(f"{SCORES_DIR}/{c}.json")); g = tifffile.imread(gp) > 0
    half = ds == "placenta"; cut = (lambda a: np.ascontiguousarray(a[::2, ::2, ::2])) if half else (lambda a: a)
    g = cut(g); gs = surface(g); gd = ndi.distance_transform_edt(~gs, sampling=sp)
    g_fill = fill_vesicles(g) if is_ves else None
    Q = np.array([measures(cut(tifffile.imread(f"{root}/segmentations/{f}") > 0), g, gs, gd, sp, tol, g_fill) for f in r["files"]])
    j_csv = np.array([co_ds[c][f] for f in r["files"]], float); j_raw = np.array(r["judge"], float)
    row = dict(c=c, order=[spear(j_csv, Q[:, k]) for k in range(n_m)], raw_order=[spear(j_raw, Q[:, k]) for k in range(n_m)],
               vs_dice=[spear(Q[:, 0], Q[:, k]) for k in range(n_m)],
               best=[bool(np.isclose(Q[j_csv.argmax(), k], Q[:, k].max())) for k in range(n_m)],
               same_best=[int(Q[:, k].argmax() == Q[:, 0].argmax()) for k in range(n_m)])
    print(c, [round(x, 2) for x in row["order"]], flush=True)
    return row


if __name__ == "__main__":
    out = ["# Does the 3D order score depend on how true quality is measured? (`truth_metric_check.py`)", "",
           "Draft 3D CSV order (Judge v6, and raw Judge v6 scores) scored against overlap, anisotropic boundary (interior faces only), HD95, filled-vesicle and 1-to-1 instance metrics on the 7 labelled volumes.", ""]
    allrows = {}
    for ds, (root, _) in DS.items():
        is_ves = ds == "vesicle"
        M = (["Dice", "IoU", "precision", "recall", "surface Dice (aniso)", "-HD95 (aniso)", "filled-vesicle Dice", "1-to-1 instance F1"]
             if is_ves else ["Dice", "IoU", "precision", "recall", "surface Dice (interior)", "-HD95", "1-to-1 component F1 (>=10 vox)"])
        co = csv_order(ds)
        gps = sorted(glob.glob(f"{root}/sample_groundtruth/*_gt.tif*"))
        with ProcessPoolExecutor(min(4, len(gps))) as ex:
            rows = list(ex.map(_eval_vol, [(ds, root, gp, co, len(M)) for gp in gps]))
        allrows[ds] = rows
        out += [f"## {ds}: {len(rows)} labelled volumes", "",
                "| True quality measured by | CSV order (each volume) | Mean CSV | Mean raw judge | CSV #1 is best | Same order as Dice | Same best as Dice |",
                "|---|---|---|---|---|---|---|"]
        for k, name in enumerate(M):
            o = [r["order"][k] for r in rows]; ro = [r["raw_order"][k] for r in rows]
            out.append(f"| {name} | {', '.join(f'{x:.2f}' for x in o)} | **{np.nanmean(o):.2f}** | {np.nanmean(ro):.2f} | {sum(r['best'][k] for r in rows)} of {len(rows)} | {np.nanmean([r['vs_dice'][k] for r in rows]):.2f} | {sum(r['same_best'][k] for r in rows)} of {len(rows)} |")
        out.append("")
    json.dump(allrows, open(f"{WK}/truth_metric.json", "w"))
    open(f"{HERE}/truth_metric_report.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
