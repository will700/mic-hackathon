# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scikit-learn"]
# ///
"""Lamella quality for the judge, set on the masks we were GIVEN (Yoel's check, 16 Dec 08:10-08:20): agreement among the 3 given models of
each dev image (mean share of matching pixels with the others, as in workspaces/will/sweep-lamella/signals.py agree_pixels), calibrated
into the chance that the mask is not in the worst quarter of the 396 given masks (isotonic). Accept cut-offs per mode from conformal risk
control counted per milling sequence. An honest version (cut-offs chosen on 4 dev folds, applied to the fifth) is printed first.
Dev images only (sweep cache), the key read only for the true accuracy. Writes judge/params_lamella.json."""
import csv, json, os
import numpy as np, pandas as pd
from sklearn.isotonic import IsotonicRegression
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
SPLIT = json.load(open(os.path.join(REPO, "shared/splits/lamella_split.json")))
FOLD = {i: int(f.split("_")[1]) for f, ids in SPLIT["dev_folds"].items() for i in ids}; CL = {i: c["cluster_id"] for c in SPLIT["clusters"] for i in c["ids"]}
key = {r["image_id"]: r for r in csv.DictReader(open(os.path.join(REPO, "data/fibsem/key.csv")))}
perm = lambda i: np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)
rows = []
for i in sorted(FOLD):
    z = np.load(os.path.join(REPO, "data/_work/sweep_lamella", f"{i}.npz")); L = z["L"]; roles = np.array([key[i][s] for s in "ABCD"])[perm(i)]
    p = int(np.flatnonzero(roles == "proofread")[0]); g = [k for k in range(4) if k != p]
    for k in g:
        rows.append(dict(image=i, fold=FOLD[i], group=CL[i], agree=np.mean([(L[:, k] == L[:, o]).mean() for o in g if o != k]), acc=(L[:, k] == L[:, p]).mean()))
d = pd.DataFrame(rows); cut = d.acc.quantile(.25); d["fine"] = d.acc >= cut
ALPHA = {"cautious": 0.05, "balanced": 0.10, "lenient": 0.20}


def fit(dd):
    iso = IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(dd.agree, dd.fine.astype(float))
    q = iso.predict(dd.agree); grp = dd.group.values; n = len(set(grp)); bad = ~dd.fine.values; cuts = {}
    for m, a in ALPHA.items():
        cuts[m] = 1.01
        for t in np.unique(np.round(q, 4)):
            loss = pd.Series(bad & (q >= t)).groupby(grp).sum() / pd.Series(q >= t).groupby(grp).sum().replace(0, np.nan)
            if (n / (n + 1)) * loss.fillna(0).mean() + 1 / (n + 1) <= a: cuts[m] = float(t); break
    rej = float(np.max([t for t in np.unique(np.round(q, 4)) if bad[q <= t].mean() >= 0.8] or [-1.0]))
    return iso, cuts, min(rej, cuts["lenient"] - 1e-4)


# honest check: cut-offs from 4 folds, applied to the fifth, counted per sequence
out = []
for f in range(5):
    tr, te = d[d.fold != f], d[d.fold == f]; iso, cuts, rej = fit(tr); q = iso.predict(te.agree)
    for m in ALPHA:
        acc = q >= cuts[m]; out.append(dict(mode=m, fold=f, accepted=acc.sum(), bad_acc=(~te.fine.values & acc).sum(), n=len(te), rejected=(q <= rej).sum(), bad_rej=(~te.fine.values & (q <= rej)).sum()))
o = pd.DataFrame(out).groupby("mode").sum()
print(f"bad = given masks below {cut:.4f} pixel accuracy ({(~d.fine).sum()} of {len(d)}); cross-fitted over 5 dev folds:")
for m, r in o.iterrows():
    print(f"  {m}: accepted {r.accepted}/{r.n}, bad among accepted {r.bad_acc / max(r.accepted, 1):.3f}; rejected {r.rejected}, of them bad {r.bad_rej}")
iso, cuts, rej = fit(d)
json.dump(dict(version="lamella-given-1", bad_below_accuracy=float(cut), iso_x=[float(x) for x in iso.X_thresholds_], iso_y=[float(y) for y in iso.y_thresholds_],
               accept_from=cuts, reject_below=rej, n_masks=len(d), n_sequences=int(d.group.nunique())), open(os.path.join(HERE, "params_lamella.json"), "w"), indent=1)
print("final cuts", {k: round(v, 3) for k, v in cuts.items()}, "reject <=", round(rej, 3))
