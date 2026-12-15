# /// script
# dependencies = ["numpy", "scipy", "tifffile", "scikit-image", "pandas", "scikit-learn", "torch"]
# ///
"""FINAL CHECK ONLY (run once, after every signal and parameter was fixed on the synthetic benchmark).

For the 5 ground-truth tomograms: compute every signal on the 8 real candidates exactly as bench.py does for the
unlabelled cases (leave-one-out agreement), then report within-case Spearman with the TRUE Dice and top-1.
Learned combos are trained on the synthetic masks of the 42 unlabelled cases only (all of them), then applied here.
Nothing here feeds back into any choice.

Usage: PT=bounds uv run gt_check.py      -> results/gt_rows.csv, results/gt_eval_<PT>.csv
"""
import os, glob, zlib
import numpy as np, pandas as pd, tifffile, torch
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge
from common import ROOT, CACHE, HERE, LOCKED
from pseudo import pseudo_truth, structure
from features import features, case_context, dice, SIGNALS
import ridge as R

PTK = os.environ.get("PT", "bounds")
OUT = os.path.join(HERE, "results")
GT = sorted(LOCKED)


def load(case):
    I = tifffile.imread(os.path.join(ROOT, "image", f"{case}.tiff")).astype(np.float32)
    files = sorted(glob.glob(os.path.join(ROOT, "segmentations", f"{case}_pred_*.tif")))
    rng = np.random.default_rng(zlib.crc32(f"{case}-0".encode()))
    rng.shuffle(files)  # slot order shuffled; names dropped
    C = [tifffile.imread(f).astype(bool) for f in files]
    G = tifffile.imread(os.path.join(ROOT, "sample_groundtruth", f"{case}_gt.tiff")).astype(bool)
    return I, C, G


def maps(case, I):
    fn = f"{CACHE}/{case}_maps.npz"
    if not os.path.exists(fn):
        t = torch.from_numpy(I).to("cuda")[None, None]
        t = (t - t.mean()) / t.std()
        mu = R.blur(t, 10, 5)
        sd = torch.sqrt(torch.clamp(R.blur((t - mu) ** 2, 10, 5), min=1e-6))
        In = ((R.blur(t, 1.0, 0.5) - mu) / sd)[0, 0]
        S = torch.maximum(R.sheetness(t, 1.0), R.sheetness(t, 1.5))
        np.savez(fn, In=In.cpu().numpy().astype(np.float16), S=S.cpu().numpy().astype(np.float16))
    m = np.load(fn)
    return m["In"], m["S"]


def rows_for(case):
    fn = f"{CACHE}/gtrows_{case}.csv"
    if os.path.exists(fn):
        return pd.read_csv(fn)
    I, C, G = load(case)
    In, S = maps(case, I)
    st = structure(C)
    ctx = case_context(In, S, C)
    PT = pseudo_truth(C, PTK, st)
    rows = []
    for j, M in enumerate(C):
        others = [C[k] for k in range(8) if k != j]
        r = dict(case=case, kind="real", damage=st["role"][j], slot=j, dice_true=dice(M, G),
                 dice_pt=dice(M, PT), prec=(M & G).sum() / M.sum(), rec=(M & G).sum() / G.sum())
        r.update(features(M, ctx, others))
        rows.append(r)
    d = pd.DataFrame(rows)
    d.to_csv(fn, index=False)
    print(case, "pseudo-truth Dice to GT", round(dice(PT, G), 4), flush=True)
    return d


def main():
    gt = pd.concat([rows_for(c) for c in GT])
    syn = pd.read_csv(f"{OUT}/rows_{PTK}.csv")
    syn = syn[syn.kind == "synthetic"]
    SIG = [s for s in SIGNALS if s in syn.columns]

    def z(d, cols):
        g = d.groupby("case")[cols]
        return ((d[cols] - g.transform("mean")) / (g.transform("std") + 1e-9)).fillna(0).values

    y = syn.groupby("case").dice_pt.rank(pct=True).values
    combos = {"combo_all": SIG, "combo_no_agree": [s for s in SIG if not s.startswith("agree")],
              "combo_image_only": [s for s in SIG if s.startswith("img")]}
    for name, cols in combos.items():
        m = Ridge(alpha=10).fit(z(syn, cols), y)
        gt[name] = m.predict(z(gt, cols))
    cnn_fn = f"{OUT}/cnn_gt_{PTK}.csv"
    extra = []
    if os.path.exists(cnn_fn):
        cg = pd.read_csv(cnn_fn)
        gt = gt.merge(cg[["case", "slot", "cnn_dice_hat"]], on=["case", "slot"], how="left")
        extra = ["cnn_dice_hat"]
    gt["oracle_dice_pt"] = gt["dice_pt"]  # pseudo-truth Dice: uses all 8 candidates' structure
    gt.to_csv(f"{OUT}/gt_rows.csv", index=False)
    res = []
    for s in SIG + list(combos) + extra + ["oracle_dice_pt"]:
        rh, top = [], []
        for c, g in gt.groupby("case"):
            rh.append(spearmanr(g[s], g.dice_true).correlation)
            top.append(g.loc[g[s].idxmax(), "dice_true"] == g.dice_true.max())
        res.append(dict(signal=s, gt_rho_mean=np.nanmean(rh), gt_rho_min=np.nanmin(rh), gt_top1=int(np.sum(top)),
                        **{f"rho_{c[-3:]}": v for c, v in zip(sorted(gt.case.unique()), rh)}))
    E = pd.DataFrame(res)
    E.to_csv(f"{OUT}/gt_eval_{PTK}.csv", index=False)
    pd.set_option("display.width", 250)
    print(E.round(2).to_string(index=False))
    print(gt.groupby("damage")[["dice_true", "prec", "rec"]].mean().round(3))


if __name__ == "__main__":
    main()
