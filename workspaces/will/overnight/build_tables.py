# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "scikit-image", "pandas", "tifffile"]
# ///
"""Compute every technique on every mask (0, 2 and all other masks), the truth, the mistakes and the regions, per case.

usage: uv run build_tables.py WORKERS [lamella|vesicle|placenta ...]      (FINAL=1 also scores the labelled volumes)
Per-case results are cached in data/_work/overnight/tab/{case}.pkl (keyed by the case's mask list), so a rerun only
does new cases or cases whose masks changed. assemble.py turns them into the design tables.

Masks per case:
  lamella  : 3 given models (model_1..3) + track 1 fold models (whatever has finished). Truth: proofread label.
             The proofread label is never a candidate and never an 'other'.
  vesicle, placenta : track 1 models (loop: trained on the other half; sealed/labelled: trained on half 0).
             Truth: vote of the given candidates (loop, sealed); the real label for labelled volumes, only with FINAL=1.
"""
import csv, glob, json, os, pickle, sys, time, zlib
from multiprocessing import Pool
import numpy as np, scipy.ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import techniques as T  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "../../.."))
W = os.path.join(REPO, "data/_work/overnight")
TAB = os.path.join(W, "tab"); os.makedirs(TAB, exist_ok=True)
SPLIT = json.load(open(os.path.join(REPO, "shared/splits/lamella_split.json")))
FOLD = {i: int(f.split("_")[1]) for f, ids in SPLIT["dev_folds"].items() for i in ids}
CLUSTER = {i: c["cluster_id"] for c in SPLIT["clusters"] for i in c["ids"]}
T1 = json.load(open(f"{W}/t1/split.json"))
FINAL = os.environ.get("FINAL") == "1"
CFG = {  # object definition per dataset (what counts as the object), not the dataset's name; spacing per axis; block size
    "lamella": dict(fg=[2], frag=[1, 2, 3, 4], layer=(1, 2), spacing=(1, 1), block=(64, 64), binary=False),
    "vesicle": dict(fg=[1], frag=[1], spacing=(2, 1, 1), block=(5, 64, 64), binary=True),
    "placenta": dict(fg=[1], frag=[1], spacing=(1, 1, 1), block=(32, 32, 32), binary=True),
    "synapse": dict(fg=[1], frag=[1], spacing=(1, 1, 1), block=(16, 64, 64), binary=True),
    "mito": dict(fg=[1], frag=[1], spacing=(1, 1, 1), block=(16, 64, 64), binary=True),
}
T1RECIPES = ["u2d_s0", "u2d_s1", "u2d_short", "u2d_small", "u2d_3dir", "u3d_s0", "u3d_s1", "u3d_few", "u2d_s2", "u2d_lowres", "u3d_long"]
LRECIPES = ["l_s0", "l_s1", "l_short", "l_small", "l_lowres", "l_8bit", "l_few", "l_noaug"]


def perm(i):
    return np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)


def lamella_case(i):
    key = {r["image_id"]: r for r in csv.DictReader(open(os.path.join(REPO, "data/fibsem/key.csv")))}
    z = np.load(os.path.join(REPO, "data/_work/sweep_lamella", f"{i}.npz"))
    img = z["img"].astype(np.float32)
    roles = np.array([key[i][s] for s in "ABCD"])[perm(i)]
    L = z["L"].reshape(512, 768, 4)
    truth = L[..., int(np.flatnonzero(roles == "proofread")[0])]
    masks = []
    for k in range(4):
        if roles[k] != "proofread":
            masks.append(dict(mask_id=f"{i}/{roles[k]}", source=roles[k], recipe="given", seed=-1, m=L[..., k].copy()))
    for r in LRECIPES:
        f = f"{W}/t1/lam/{i}__{r}.npz"
        if os.path.exists(f) and os.path.exists(f"{W}/t1/lam/_done_{r}_f{FOLD[i]}"):
            masks.append(dict(mask_id=f"{i}/{r}", source="track1", recipe=r, seed=1 if r.endswith("s1") else 0, m=np.load(f)["label"]))
    return img, masks, truth, "proofread", dict(case=i, dataset="lamella", group=CLUSTER[i], fold=FOLD[i], part="loop")


def vol_case(c):
    info = T1[c]; ds = {"ves": "vesicle", "pla": "placenta", "syn": "synapse", "mito": "mito"}[info["dataset"]]
    z = np.load(f"{W}/t1/cache/{c}.npz"); sh = tuple(z["shape"])
    img = z["img"].astype(np.float32)
    vote = np.unpackbits(z["vote"], axis=-1)[..., : sh[-1]].astype(np.uint8)
    h = 1 - info["half"] if info["part"] == "loop" else 0
    masks = []
    for r in T1RECIPES:
        f = f"{W}/t1/masks/{c}__{r}__h{h}.npz"
        if os.path.exists(f):
            q = np.load(f)
            masks.append(dict(mask_id=f"{c}/{r}", source="track1", recipe=r, seed=1 if r.endswith("s1") else 0,
                              m=np.unpackbits(q["mask"], axis=-1)[..., : sh[-1]].astype(np.uint8)))
    truth, kind = vote, ("label" if ds in ("synapse", "mito") else "vote")
    if info["part"] == "labelled":
        truth, kind = None, "label"
        if FINAL:
            import tifffile
            if ds == "vesicle":
                truth = (tifffile.imread(os.path.join(REPO, f"data/cryoet/CryoET_Synaptic_Vesicle/sample_groundtruth/{c}_gt.tiff")) > 0).astype(np.uint8)
            else:
                g = tifffile.imread(os.path.join(REPO, f"data/placenta/Hackathon/sample_groundtruth/{c}_gt.tif")) > 0
                truth = (g.reshape(256, 2, 256, 2, 256, 2).mean((1, 3, 5)) >= 0.5).astype(np.uint8)
    # folds for 3D loop volumes: 5 folds by volume, fixed
    fold = int(zlib.crc32(c.encode()) % 5) if info["part"] == "loop" else -1
    return img, masks, truth, kind, dict(case=c, dataset=ds, group=c, fold=fold, part=info["part"])


def image_measures(img, masks, ctx):
    g1 = ctx["g1"]
    noise = float(np.median(np.abs(img - g1)) * 1.4826)
    contrast = float(ctx["g4"].std())
    sharp = float(ctx["grad"].mean() / (contrast + 1e-9))
    colm = img.mean(axis=tuple(range(img.ndim - 1)))  # mean per column (last axis)
    hp = colm - ndi.uniform_filter1d(colm, 31)
    stripes = float(hp.std() / (img.std() + 1e-9))
    union = np.any([m["m"] > 0 for m in masks], 0) if masks else np.zeros(img.shape, bool)
    dark = float((ctx["dark"] & union).sum() / max(union.sum(), 1))
    return dict(img_noise=noise, img_contrast=contrast, img_sharpness=sharp, img_stripes=stripes, img_brightness=float(img.mean()), img_dark_share=dark)


def mistakes(m, truth, binary, tb_dist):
    """Share of each kind of mistake. 3D: normalised by the true object size; lamella: by the image size."""
    wrong = m != truth
    near = tb_dist <= 2
    if binary:
        fp, fn = (m > 0) & (truth == 0), (m == 0) & (truth > 0)
        den = max(truth.sum(), 1)
        e = dict(err_extra=(fp & ~near).sum() / den, err_thick=(fp & near).sum() / den, err_thin=(fn & near).sum() / den,
                 err_missing=(fn & ~near).sum() / den, err_class=0.0)
        lt, nt = ndi.label(truth > 0); lp, npc = ndi.label(m > 0)
        both = (lt > 0) & (lp > 0)
        pairs = np.unique(np.stack([lt[both], lp[both]], 1), axis=0) if both.any() else np.zeros((0, 2), int)
        merged = (np.bincount(pairs[:, 1], minlength=npc + 1)[1:] > 1).sum() / max(nt, 1) if len(pairs) else 0.0
        split = (np.bincount(pairs[:, 0], minlength=nt + 1)[1:] > 1).sum() / max(nt, 1) if len(pairs) else 0.0
        e.update(err_merged=float(merged), err_split=float(split))
        q = 2 * ((m > 0) & (truth > 0)).sum() / ((m > 0).sum() + (truth > 0).sum() + 1e-9)
    else:
        obj = lambda x: np.isin(x, [1, 2, 3])
        N = m.size
        e = dict(err_thick=(wrong & near & obj(m)).sum() / N, err_thin=(wrong & near & ~obj(m)).sum() / N,
                 err_extra=(wrong & ~near & obj(m) & ~obj(truth)).sum() / N, err_missing=(wrong & ~near & ~obj(m) & obj(truth)).sum() / N)
        e["err_class"] = (wrong & ~near).sum() / N - e["err_extra"] - e["err_missing"]
        lt, nt = ndi.label(truth == 2); lp, npc = ndi.label(m == 2)
        e.update(err_merged=float(max(0, nt - npc) / max(nt, 1)), err_split=float(max(0, npc - nt) / max(nt, 1)))
        q = 1 - wrong.mean()
    return float(q), {k: float(v) for k, v in e.items()}, int(wrong.sum())


def blocks(shape, bs):
    grids = [range(0, n, b) for n, b in zip(shape, bs)]
    import itertools
    return [tuple(slice(s, s + b) for s, b in zip(st, bs)) for st in itertools.product(*grids)]


def do_case(arg):
    loader, c = arg
    t_start = time.time()
    img, masks, truth, tkind, cinfo = loader(c)
    ds = cinfo["dataset"]; cfg = CFG[ds]
    keyf = f"{TAB}/{c}.pkl"
    sig = (sorted(m["mask_id"] for m in masks), FINAL and cinfo["part"] == "labelled", T.__file__ and os.path.getmtime(T.__file__), "est1")
    if os.path.exists(keyf):
        old = pickle.load(open(keyf, "rb"))
        if old.get("sig") == sig:
            return c, "cached"
    if len(masks) < 3:
        return c, f"only {len(masks)} masks, skipped"
    ctx = T.features(img, cfg["spacing"])
    cinfo.update(image_measures(img, masks, ctx))
    rng = np.random.default_rng(zlib.crc32(c.encode()))
    classes = [1] if cfg["binary"] else [0, 1, 2, 3, 4]
    srows, mrows, grows = [], [], []
    one = {}
    maps = {}
    for mk in masks:
        m = mk["m"]; one[mk["mask_id"]] = {}; maps[mk["mask_id"]] = {}
        for tn in T.ONE:
            t0 = time.time()
            try:
                kw = dict(fg=cfg["frag"] if tn == "shape_frag" else cfg["fg"], spacing=cfg["spacing"], rng=rng, layer=cfg.get("layer"))
                r = T.FUN[tn](img, m, ctx, **kw)
                st = "ok" if r is not None else "not_applicable"
            except Exception as ex:  # noqa
                r, st = None, "failed"; print(c, tn, "FAILED", repr(ex), flush=True)
            dt = time.time() - t0
            one[mk["mask_id"]][tn] = (None if r is None else r["value"], dt, st, None if r is None else r["reason"])
            if r is not None and r.get("map") is not None:
                maps[mk["mask_id"]][tn] = r["map"]
    fits = {k: v["fit_self"][0] or 0.0 for k, v in one.items()}
    # others-techniques: n_others = 0 (not applicable), 2 (two random others), all
    allm = {mk["mask_id"]: mk["m"] for mk in masks}
    for mk in masks:
        mid = mk["mask_id"]; rest = [k for k in allm if k != mid]
        sets = {0: [], 2: list(rng.choice(rest, 2, replace=False)), len(rest): rest}
        for n, oth in sets.items():
            for tn in T.ONE:
                v, dt, st, rs = one[mid][tn]
                srows.append(dict(mask_id=mid, technique=tn, n_others=n, value=v, seconds=dt, status=st, reason=rs))
            for tn in T.OTHERS:
                if n == 0:
                    srows.append(dict(mask_id=mid, technique=tn, n_others=0, value=None, seconds=0.0, status="not_applicable", reason=None)); continue
                t0 = time.time()
                try:
                    r = T.FUN[tn](img, mk["m"], ctx, others=[allm[o] for o in oth], classes=classes, binary=cfg["binary"], other_fits=[fits[o] for o in oth], fg=cfg["fg"])
                    st = "ok"
                except Exception as ex:  # noqa
                    r, st = None, "failed"; print(c, tn, "FAILED", repr(ex), flush=True)
                srows.append(dict(mask_id=mid, technique=tn, n_others=n, value=None if r is None else r["value"], seconds=time.time() - t0, status=st,
                                  reason=None if r is None else r["reason"]))
                if n == len(rest) and r is not None and r.get("map") is not None:
                    maps[mid][tn] = r["map"]
    # truth, mistakes, regions
    have_truth = truth is not None
    if have_truth:
        tb = T._border(truth)
        tb_dist = ndi.distance_transform_edt(~tb, sampling=cfg["spacing"])
    union_b = np.any([T._border(mk["m"]) for mk in masks], 0)
    blist = [b for b in blocks(img.shape, cfg["block"]) if union_b[b].any()]
    for mk in masks:
        mid, m = mk["mask_id"], mk["m"]
        row = dict(mask_id=mid, case=c, source=mk["source"], recipe=mk["recipe"], seed=mk["seed"], truth_kind=tkind, n_pixels=int(m.size))
        if have_truth:
            q, e, nw = mistakes(m, truth, cfg["binary"], tb_dist)
            row.update(true_quality=q, n_wrong=nw, **e)
            wrong = m != truth
        # label-free estimate of the kinds of mistake: the same classification, against the vote of the OTHER masks
        oth = [allm[o] for o in allm if o != mid]
        v_, _ = T._vote(oth, cfg["binary"])
        if not cfg["binary"]: v_ = v_.astype(m.dtype)
        vd = ndi.distance_transform_edt(~T._border(v_), sampling=cfg["spacing"])
        _, est, _ = mistakes(m, v_, cfg["binary"], vd)
        row.update({"est_" + k: v for k, v in est.items()})
        mrows.append(row)
        mb = T._border(m)
        mdist = ndi.distance_transform_edt(~mb, sampling=cfg["spacing"]) if mb.any() else np.full(m.shape, 1e3)
        for j, b in enumerate(blist):
            g = dict(mask_id=mid, region=j, pixels=int(img[b].size), brightness=float(img[b].mean()), contrast=float(img[b].std()),
                     border_distance=float(mdist[b].min()), z0=b[0].start)
            if have_truth:
                w_ = wrong[b]
                g["wrong_share"] = float(w_.mean())
                if w_.any():
                    near = tb_dist[b] <= 2
                    if cfg["binary"]:
                        fp = (m[b] > 0) & w_
                        k4 = {"thick": (fp & near).sum(), "extra": (fp & ~near).sum(), "thin": (~fp & w_ & near).sum(), "missing": (~fp & w_ & ~near).sum()}
                    else:
                        k4 = {"thick": (w_ & near & np.isin(m[b], [1, 2, 3])).sum(), "thin": (w_ & near & ~np.isin(m[b], [1, 2, 3])).sum(), "class": (w_ & ~near).sum()}
                    g["kind"] = max(k4, key=k4.get)
                else:
                    g["kind"] = None
            for tn, mp in maps[mid].items():
                g[f"t_{tn}"] = float(mp[b].mean())
            grows.append(g)
    out = dict(sig=sig, case=cinfo, masks=mrows, scores=srows, regions=grows, seconds=time.time() - t_start)
    pickle.dump(out, open(keyf, "wb"))
    return c, f"{len(masks)} masks {len(blist)} regions {time.time() - t_start:.0f}s"


def main():
    nw = int(sys.argv[1]); which = sys.argv[2:] or ["lamella", "vesicle", "placenta"]
    jobs = []
    if "lamella" in which:
        jobs += [(lamella_case, i) for i in sorted(FOLD)]
    for ds, short in (("vesicle", "ves"), ("placenta", "pla"), ("synapse", "syn"), ("mito", "mito")):
        if ds in which:
            jobs += [(vol_case, c) for c, v in sorted(T1.items()) if v["dataset"] == short and v["part"] != "excluded"]
    with Pool(nw, maxtasksperchild=4) as p:
        for c, msg in p.imap_unordered(do_case, jobs):
            print(c, msg, flush=True)


if __name__ == "__main__":
    main()
