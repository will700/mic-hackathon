# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "scikit-image", "pandas", "tifffile"]
# ///
"""Post-pass over the per-case pickles of 3D cases (no rebuild):
 1. Object-aware mistake kinds for binary masks (visual round 3: a whole missed vesicle used to count as 'too thin'):
    missing = false-negative voxels in true objects the mask barely touches (< 10% found) or deeper than 2 px inside the truth;
    extra   = false-positive voxels in mask objects that barely touch the truth, or more than 2 px outside it;
    thick / thin = the remaining false positives / false negatives (within 2 px of the true border). Same for est_err_* against
    the vote of the other masks (label-free).
 2. New technique shape_frame (3D only): share of the mask in the outer 10 px frame of each slice, relative to the mask's share
    overall (negated: higher = better). Rows added for every n_others, plus a t_shape_frame region column (empty: no map).
usage: uv run post.py WORKERS        (FINAL=1 like build_tables for labelled volumes)
"""
import glob, os, pickle, sys
from multiprocessing import Pool
import numpy as np, scipy.ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_tables as B, techniques as T  # noqa


def kinds(m, t, spacing):
    m, t = m > 0, t > 0
    den = max(t.sum(), 1)
    lt, nt = ndi.label(t); lp, npc = ndi.label(m)
    ov_t = np.bincount(lt[m].ravel(), minlength=nt + 1) / np.maximum(np.bincount(lt.ravel(), minlength=nt + 1), 1)
    ov_p = np.bincount(lp[t].ravel(), minlength=npc + 1) / np.maximum(np.bincount(lp.ravel(), minlength=npc + 1), 1)
    missed_obj = (ov_t < 0.1)[lt] & t; extra_obj = (ov_p < 0.1)[lp] & m
    din = ndi.distance_transform_edt(t, sampling=spacing); dout = ndi.distance_transform_edt(~t, sampling=spacing)
    fn, fp = t & ~m, m & ~t
    missing = fn & (missed_obj | (din > 2)); extra = fp & (extra_obj | (dout > 2))
    return {"err_missing": missing.sum() / den, "err_extra": extra.sum() / den, "err_thin": (fn & ~missing).sum() / den, "err_thick": (fp & ~extra).sum() / den}


def frame(m):
    if m.ndim != 3: return None
    fr = np.zeros(m.shape[1:], bool); fr[:10] = fr[-10:] = True; fr[:, :10] = fr[:, -10:] = True
    return -float((m[:, fr] > 0).mean() / max((m > 0).mean(), 1e-9))


def do(path):
    o = pickle.load(open(path, "rb"))
    if o["case"]["dataset"] == "lamella" or o.get("post") == 2: return os.path.basename(path), "skip"
    c = o["case"]["case"]
    img, masks, truth, *_ = B.vol_case(c)
    if sorted(m["mask_id"] for m in masks) != o["sig"][0]: return c, "masks changed, rebuild first"
    sp = B.CFG[o["case"]["dataset"]]["spacing"]
    allm = {m["mask_id"]: m["m"] for m in masks}
    rows = {r["mask_id"]: r for r in o["masks"]}
    for mid, m in allm.items():
        if truth is not None and "true_quality" in rows[mid]:
            rows[mid].update({k: float(v) for k, v in kinds(m, truth, sp).items()})
        v_, _ = T._vote([allm[x] for x in allm if x != mid], True)
        rows[mid].update({"est_" + k: float(v) for k, v in kinds(m, v_, sp).items()})
    o["scores"] = [s for s in o["scores"] if s["technique"] != "shape_frame"]
    ns = sorted({s["n_others"] for s in o["scores"]})
    for mid, m in allm.items():
        v = frame(m)
        for n in ns:
            o["scores"].append(dict(mask_id=mid, technique="shape_frame", n_others=n, value=v, seconds=0.0, status="ok" if v is not None else "not_applicable", reason=None))
    for g in o["regions"]: g.setdefault("t_shape_frame", float("nan"))
    o["post"] = 2
    pickle.dump(o, open(path, "wb"))
    return c, "done"


if __name__ == "__main__":
    with Pool(int(sys.argv[1])) as p:
        for c, msg in p.imap_unordered(do, sorted(glob.glob(f"{B.TAB}/*.pkl"))):
            if msg != "skip": print(c, msg, flush=True)
