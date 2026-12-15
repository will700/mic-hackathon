# /// script
# dependencies = ["numpy", "scipy", "tifffile", "scikit-image", "pandas"]
# ///
"""Synthetic-damage benchmark + real-candidate features, one row per mask, for the 42 unlabelled cases.

PT=bounds (default) | maj5   pseudo-truth kind (see pseudo.py)
Usage: PT=bounds uv run bench.py [case ...]
Writes cache/rows_<PT>_<case>.csv, then results/rows_<PT>.csv.
"""
import os, sys, time, traceback, zlib
import numpy as np, pandas as pd
from multiprocessing import Pool
from common import cases, load_candidates, CACHE, HERE
from pseudo import pseudo_truth, structure
from damage import DAMAGES, build_ctx
from features import features, case_context, dice

PTK = os.environ.get("PT", "bounds")
OUT = os.path.join(HERE, "results")
os.makedirs(OUT, exist_ok=True)


def run_case(case):
    fn = f"{CACHE}/rows_{PTK}_{case}.csv"
    if os.path.exists(fn):
        return fn
    t0 = time.time()
    try:
        C = load_candidates(case)
        mp = np.load(f"{CACHE}/{case}_maps.npz")
        In, S = mp["In"], mp["S"]
        st = structure(C)
        PT = pseudo_truth(C, PTK, st)
        ctx = case_context(In, S, C)
        dctx = build_ctx(PT, C, S)
        rng = np.random.default_rng(zlib.crc32(case.encode()))
        rows = []
        # synthetic masks, all compared against all 8 real candidates
        masks = [("none", 0, PT)]
        for name, fnc in DAMAGES.items():
            for sev in (1, 2, 3, 4):
                masks.append((name, sev, fnc(PT, sev, rng, dctx)))
        for name, sev, M in masks:
            r = dict(case=case, kind="synthetic", damage=name, severity=sev, dice_pt=dice(M, PT),
                     vol_ratio=M.sum() / PT.sum())
            r.update(features(M, ctx, C))
            rows.append(r)
        # real candidates, leave-one-out against the other 7; role is descriptive only
        for j, M in enumerate(C):
            others = [C[k] for k in range(len(C)) if k != j]
            r = dict(case=case, kind="real", damage=st["role"][j], severity=-1, dice_pt=dice(M, PT),
                     vol_ratio=M.sum() / PT.sum(), slot=j)
            r.update(features(M, ctx, others))
            rows.append(r)
        pd.DataFrame(rows).to_csv(fn, index=False)
        print(case, f"{time.time() - t0:.0f}s", flush=True)
    except Exception:
        traceback.print_exc()
        return None
    return fn


if __name__ == "__main__":
    cs = sys.argv[1:] or cases()
    if os.environ.get("REVERSE"):
        cs = cs[::-1]
    with Pool(min(int(os.environ.get("NPROC", 14)), len(cs)), maxtasksperchild=1) as p:
        fns = p.map(run_case, cs, chunksize=1)
    if len(sys.argv) == 1:
        df = pd.concat([pd.read_csv(f) for f in fns if f])
        df.to_csv(f"{OUT}/rows_{PTK}.csv", index=False)
        print(df.shape)
