# /// script
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "joblib"]
# ///
"""Do pixels that ALL three lamella models get wrong (which no vote can fix) sit in dark / faint / soft places?
Per image: rate of all-three-wrong pixels by brightness and contrast decile (inside each proofread material, so
material is not the explanation); then counted per milling sequence so near-identical frames count once.
Also: share of all-three-wrong pixels caught by flagging the darkest 20% or lowest-contrast 20% of each material."""
import csv, json
from pathlib import Path
import numpy as np, tifffile
from scipy import ndimage as ndi
from joblib import Parallel, delayed
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
LAM = ROOT / "data/fibsem"
S = json.load(open(ROOT / "shared/splits/lamella_split.json")); DEV = sorted(S["dev"])
SEQ = {i: c["cluster_id"] for c in S["clusters"] for i in c["ids"]}
ROWS = {r["image_id"]: r for r in csv.DictReader(open(LAM / "data.csv"))}
KEY = {r["image_id"]: r for r in csv.DictReader(open(LAM / "key.csv"))}

def one(i):
    slot = {v: s for s, v in KEY[i].items() if s in "ABCD"}
    a = tifffile.imread(LAM / ROWS[i]["image"]).astype(np.float32); a = a[..., 0] if a.ndim == 3 else a
    lo, hi = np.percentile(a, [1, 99]); img = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
    P = tifffile.imread(LAM / ROWS[i][f"label_{slot['proofread']}"])
    M = [tifffile.imread(LAM / ROWS[i][f"label_{slot[m]}"]) for m in ("model_1", "model_2", "model_3")]
    allw = (M[0] != P) & (M[1] != P) & (M[2] != P)
    agree_wrong = allw & (M[0] == M[1]) & (M[1] == M[2])       # unanimous and wrong: invisible to disagreement
    mu = ndi.gaussian_filter(img, 4); sd = np.sqrt(np.maximum(ndi.gaussian_filter(img**2, 4) - mu**2, 0))
    out = {"id": i, "seq": SEQ[i], "n_all": int(allw.sum()), "n_agree": int(agree_wrong.sum()), "N": int(P.size)}
    for name, F in (("dark", -mu), ("flat", -sd)):
        flag = np.zeros_like(allw)
        for c in range(5):
            sel = P == c
            if sel.sum() < 500: continue
            flag |= sel & (F >= np.quantile(F[sel], 0.8))       # worst 20% of each material
        out[name] = {"flag_share": float(flag.mean()), "caught_all": int((allw & flag).sum()),
                     "caught_agree": int((agree_wrong & flag).sum())}
    either = np.zeros_like(allw)
    return out

R = Parallel(n_jobs=32)(delayed(one)(i) for i in DEV)
json.dump(R, open(ROOT / "data/_work/conditions/shared_errors.json", "w"))
rng = np.random.default_rng(0); seqs = sorted({r["seq"] for r in R})
def by_seq(fn):
    vals = {}
    for r in R: vals.setdefault(r["seq"], []).append(r)
    per = np.array([fn(vals[s]) for s in seqs]); per = per[~np.isnan(per)]
    bs = [np.mean(rng.choice(per, len(per))) for _ in range(2000)]
    return per.mean(), *np.percentile(bs, [2.5, 97.5]), len(per)
tot_all = sum(r["n_all"] for r in R); tot_ag = sum(r["n_agree"] for r in R)
print(f"all-three-wrong pixels: {100*tot_all/sum(r['N'] for r in R):.3f}% of all pixels; unanimous-and-wrong: {100*tot_ag/max(tot_all,1):.0f}% of those")
for name in ("dark", "flat"):
    fs = np.mean([r[name]["flag_share"] for r in R])
    for kind, nk in (("caught_all", "n_all"), ("caught_agree", "n_agree")):
        pooled = sum(r[name][kind] for r in R) / max(sum(r[nk] for r in R), 1)
        m, lo, hi, n = by_seq(lambda rs: (sum(r[name][kind] for r in rs) / sum(r[nk] for r in rs)) if sum(r[nk] for r in rs) > 100 else np.nan)
        print(f"{name:5s} flag (worst 20% per material, {100*fs:.0f}% of pixels) catches {kind[7:]:5s}: pooled {100*pooled:.0f}%, "
              f"per sequence {100*m:.0f}% [{100*lo:.0f}, {100*hi:.0f}] over {n} sequences (luck 20%)")
