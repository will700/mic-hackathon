# /// script
# dependencies = ["numpy", "scipy", "tifffile", "scikit-image", "pandas", "torch"]
# ///
"""A small 3D CNN error-predictor, trained on (image, mask) -> (false-positive map, false-negative map) where the
errors are measured against the PSEUDO-truth of synthetic damaged masks. Grouped 6-fold CV across cases: a case's
masks are only ever scored by a model that never saw that case.

The mask score is the predicted Dice: tp = |M| - sum p_fp over M; Dice_hat = 2tp / (2tp + sum p_fp + sum p_fn),
with p_fn summed over voxels within 6 px of the mask or of any candidate.

Stages:  uv run cnn.py prep      (CPU, regenerates the exact benchmark masks, saves patches + packed masks)
         uv run cnn.py train     (GPU, 6 folds; HOLDOUT_TYPES=1 also runs the damage-type-held-out variant)
Output: results/cnn_<PT>.csv  (case, kind, damage, severity, slot, cnn_dice_hat[, cnn_typeheldout])
"""
import os, sys, zlib, time
import numpy as np, pandas as pd
import scipy.ndimage as ndi
from multiprocessing import Pool
from common import cases, load_candidates, CACHE, HERE
from pseudo import pseudo_truth, structure
from damage import DAMAGES, build_ctx

PTK = os.environ.get("PT", "bounds")
PD = os.path.join(CACHE, f"cnn_{PTK}")
os.makedirs(PD, exist_ok=True)
PZ, PY, PX = 16, 64, 64
NPATCH = 12  # patches per mask
X2D = np.zeros((3, 3, 3), bool)
X2D[1] = ndi.generate_binary_structure(2, 1)
TYPES_A = ["thin", "speckle", "punch_holes", "false_rings", "merge", "shift"]  # for the type-held-out split


def gen_masks(case):
    """Same masks, same order, same rng as bench.py."""
    C = load_candidates(case)
    mp = np.load(f"{CACHE}/{case}_maps.npz")
    S = mp["S"]
    st = structure(C)
    PT = pseudo_truth(C, PTK, st)
    dctx = build_ctx(PT, C, S)
    rng = np.random.default_rng(zlib.crc32(case.encode()))
    masks = [("synthetic", "none", 0, -1, PT)]
    for name, fnc in DAMAGES.items():
        for sev in (1, 2, 3, 4):
            masks.append(("synthetic", name, sev, -1, fnc(PT, sev, rng, dctx)))
    for j, M in enumerate(C):
        masks.append(("real", st["role"][j], -1, j, M))
    return mp["In"], PT, C, masks


def prep_case(case):
    fn = f"{PD}/{case}.npz"
    if os.path.exists(fn):
        return
    In, PT, C, masks = gen_masks(case)
    near = ndi.binary_dilation(np.any(C, 0), X2D, iterations=6)
    rng = np.random.default_rng(zlib.crc32(("p" + case).encode()))
    Z, Y, X = PT.shape
    imgs, msk, fps, fns, mtype = [], [], [], [], []
    for mi, (kind, name, sev, slot, M) in enumerate(masks):
        if kind != "synthetic":
            continue
        cand = np.argwhere(M | PT | near)
        for _ in range(NPATCH):
            z, y, x = cand[rng.integers(len(cand))]
            z0 = int(np.clip(z - PZ // 2, 0, Z - PZ)); y0 = int(np.clip(y - PY // 2, 0, Y - PY))
            x0 = int(np.clip(x - PX // 2, 0, X - PX))
            sl = (slice(z0, z0 + PZ), slice(y0, y0 + PY), slice(x0, x0 + PX))
            imgs.append(In[sl]); msk.append(M[sl]); fps.append(M[sl] & ~PT[sl]); fns.append(PT[sl] & ~M[sl])
            mtype.append(name)
    meta = [(k, n, s, sl) for (k, n, s, sl, _) in masks]
    np.savez(fn, img=np.stack(imgs).astype(np.float16), msk=np.stack(msk), fp=np.stack(fps), fn=np.stack(fns),
             mtype=np.array(mtype), shape=np.array(PT.shape),
             packed=np.stack([np.packbits(m[4].ravel()) for m in masks]),
             near=np.packbits(near.ravel()), In=In,
             meta_kind=np.array([m[0] for m in meta]), meta_name=np.array([m[1] for m in meta]),
             meta_sev=np.array([m[2] for m in meta]), meta_slot=np.array([m[3] for m in meta]))
    print("prep", case, flush=True)


def net():
    import torch.nn as nn

    def blk(i, o):
        return nn.Sequential(nn.Conv3d(i, o, 3, padding=1), nn.GroupNorm(4, o), nn.GELU(),
                             nn.Conv3d(o, o, 3, padding=1), nn.GroupNorm(4, o), nn.GELU())

    class U(nn.Module):
        def __init__(s):
            super().__init__()
            s.e1, s.e2, s.e3 = blk(2, 16), blk(16, 32), blk(32, 64)
            s.d2, s.d1 = blk(64 + 32, 32), blk(32 + 16, 16)
            s.out = nn.Conv3d(16, 2, 1)
            s.pool = nn.MaxPool3d((1, 2, 2))
            s.up = nn.Upsample(scale_factor=(1, 2, 2), mode="trilinear", align_corners=False)

        def forward(s, x):
            import torch
            a = s.e1(x); b = s.e2(s.pool(a)); c = s.e3(s.pool(b))
            d = s.d2(torch.cat([s.up(c), b], 1)); e = s.d1(torch.cat([s.up(d), a], 1))
            return s.out(e)
    return U()


def fit(X, Y, seed, steps):
    import torch, torch.nn.functional as F
    dev = "cuda"
    torch.manual_seed(seed)
    m = net().to(dev)
    opt = torch.optim.AdamW(m.parameters(), 2e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=steps)
    pw = torch.tensor([20.0, 20.0], device=dev).view(1, 2, 1, 1, 1)
    for it in range(steps):
        idx = torch.randint(0, len(X), (48,), device=dev)
        xb, yb = X[idx].float(), Y[idx].float()
        if np.random.rand() < 0.5:
            xb, yb = xb.flip(-1), yb.flip(-1)
        if np.random.rand() < 0.5:
            xb, yb = xb.flip(-2), yb.flip(-2)
        with torch.autocast("cuda", torch.bfloat16):
            lo = m(xb)
        loss = F.binary_cross_entropy_with_logits(lo.float(), yb, pos_weight=pw)
        opt.zero_grad(); loss.backward(); opt.step(); sched.step()
    m.eval()
    return m


def score(m, In, near, M):
    import torch
    dev = "cuda"
    I = torch.from_numpy(In.astype(np.float32)).to(dev)[None, None]
    Mt = torch.from_numpy(M).to(dev)[None, None].float()
    with torch.no_grad(), torch.autocast("cuda", torch.bfloat16):
        p = torch.sigmoid(m(torch.cat([I, Mt], 1)).float())[0]
    region = torch.from_numpy(near | ndi.binary_dilation(M, X2D, iterations=6)).to(dev)
    fp = float((p[0] * Mt[0, 0]).sum()); fn = float((p[1] * (1 - Mt[0, 0]) * region).sum())
    tp = float(Mt.sum()) - fp
    return 2 * tp / max(2 * tp + fp + fn, 1)


def final_gt():
    """FINAL CHECK: train one model on all 42 unlabelled cases' synthetic patches, score the 5 GT cases' candidates."""
    import torch
    from gt_check import load, maps, GT
    cs = sorted(cases())
    X, Y = [], []
    for c in cs:
        d = np.load(f"{PD}/{c}.npz")
        X.append(np.stack([d["img"], d["msk"]], 1)); Y.append(np.stack([d["fp"], d["fn"]], 1))
    X = torch.from_numpy(np.concatenate(X)).to("cuda", torch.float16)
    Y = torch.from_numpy(np.concatenate(Y)).to("cuda", torch.float16)
    m = fit(X, Y, 0, int(os.environ.get("STEPS", 2500)))
    del X, Y
    rows = []
    for c in GT:
        I, C, G = load(c)
        In, S = maps(c, I)
        near = ndi.binary_dilation(np.any(C, 0), X2D, iterations=6)
        for j, M in enumerate(C):
            rows.append(dict(case=c, slot=j, cnn_dice_hat=score(m, In, near, M)))
    pd.DataFrame(rows).to_csv(os.path.join(HERE, "results", f"cnn_gt_{PTK}.csv"), index=False)
    print("cnn gt done")


def train_eval():
    import torch, torch.nn.functional as F
    dev = "cuda"
    cs = np.array(sorted(cases()))
    folds = np.array_split(np.random.default_rng(0).permutation(cs), 6)
    data = {c: np.load(f"{PD}/{c}.npz") for c in cs}
    variants = [("cnn_dice_hat", None)]
    if os.environ.get("HOLDOUT_TYPES"):
        TB = [t for t in DAMAGES if t not in TYPES_A]
        variants += [("cnn_typeheldout_A", TYPES_A), ("cnn_typeheldout_B", TB)]  # train on these types only
    if os.environ.get("ONLY_VARIANT"):  # run one variant / one fold per process, so folds can run side by side
        variants = [v for v in variants if v[0] == os.environ["ONLY_VARIANT"]]
    only_fold = os.environ.get("ONLY_FOLD")
    rows = {}
    for vname, train_types in variants:
        for fi, f in enumerate(folds):
            if only_fold is not None and fi != int(only_fold):
                continue
            t0 = time.time()
            tr = [c for c in cs if c not in f]
            X, Yfp, Yfn = [], [], []
            for c in tr:
                d = data[c]
                keep = np.ones(len(d["mtype"]), bool) if train_types is None else np.isin(d["mtype"], train_types + ["none"])
                X.append(np.stack([d["img"][keep], d["msk"][keep]], 1)); Yfp.append(d["fp"][keep]); Yfn.append(d["fn"][keep])
            X = torch.from_numpy(np.concatenate(X)).to(dev, torch.float16)
            Y = torch.from_numpy(np.stack([np.concatenate(Yfp), np.concatenate(Yfn)], 1)).to(dev, torch.float16)
            m = fit(X, Y, fi, int(os.environ.get("STEPS", 2500)))
            del X, Y
            for c in f:
                d = data[c]
                shp = tuple(d["shape"])
                In = d["In"]
                near = np.unpackbits(d["near"])[:np.prod(shp)].reshape(shp).astype(bool)
                for k in range(len(d["meta_kind"])):
                    M = np.unpackbits(d["packed"][k])[:np.prod(shp)].reshape(shp).astype(bool)
                    key = (c, k)
                    rows.setdefault(key, dict(case=c, kind=str(d["meta_kind"][k]), damage=str(d["meta_name"][k]),
                                              severity=int(d["meta_sev"][k]), slot=int(d["meta_slot"][k])))
                    rows[key][vname] = score(m, In, near, M)
            print(vname, "fold", fi, f"{time.time() - t0:.0f}s", flush=True)
    out = pd.DataFrame(list(rows.values()))
    part = f"_{os.environ['ONLY_VARIANT']}_f{only_fold}" if os.environ.get("ONLY_VARIANT") else ""
    out.to_csv(os.path.join(HERE, "results", f"cnn_{PTK}{part}.csv"), index=False)
    print(out.shape)


if __name__ == "__main__":
    if sys.argv[1] == "prep":
        with Pool(int(os.environ.get("NPROC", 10)), maxtasksperchild=1) as p:
            p.map(prep_case, cases(), chunksize=1)
    elif sys.argv[1] == "gt":
        final_gt()
    else:
        train_eval()
