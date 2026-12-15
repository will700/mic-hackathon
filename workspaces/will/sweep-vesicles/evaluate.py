# /// script
# dependencies = ["numpy", "scipy", "pandas", "scikit-learn", "scikit-image", "tifffile"]
# ///
"""Score every signal on the synthetic-damage benchmark and describe how it ranks the real candidates.

Usage: PT=bounds uv run evaluate.py      -> results/eval_<PT>_*.csv and printed tables
"""
import os, sys, warnings
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge
from features import SIGNALS

warnings.filterwarnings("ignore")
PTK = os.environ.get("PT", "bounds")
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results")
import glob
from common import CACHE
_f = sorted(glob.glob(f"{CACHE}/rows_{PTK}_*.csv"))
df = pd.concat([pd.read_csv(f) for f in _f])  # per-case cache (lets this run on partial results too)
print(len(_f), "cases")
SIG = [s for s in SIGNALS if s in df.columns]
syn = df[df.kind == "synthetic"].copy()
real = df[df.kind == "real"].copy()
TYPES = [t for t in syn.damage.unique() if t != "none"]


def sp(x, y):
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 4 or np.nanstd(x[m]) == 0 or np.std(y[m]) == 0:
        return np.nan
    return spearmanr(x[m], y[m]).correlation


def within_case(data, sig, target):
    return np.array([sp(g[sig].values, g[target].values) for _, g in data.groupby("case")])


def add_combos(syn, real):
    """Learned linear combinations, trained on synthetic masks with grouped CV across cases (6 folds), on
    within-case z-scored signals. Target: within-case rank of Dice to pseudo-truth."""
    out_syn, out_real = {}, {}
    sets = {"combo_all": SIG, "combo_no_agree": [s for s in SIG if not s.startswith("agree")],
            "combo_image_only": [s for s in SIG if s.startswith("img")]}

    def z(d, cols):
        g = d.groupby("case")[cols]
        return ((d[cols] - g.transform("mean")) / (g.transform("std") + 1e-9)).fillna(0).values

    cases = np.array(sorted(syn.case.unique()))
    rng = np.random.default_rng(0)
    folds = np.array_split(rng.permutation(cases), 6)
    y = syn.groupby("case").dice_pt.rank(pct=True).values
    for name, cols in sets.items():
        Xs, Xr = z(syn, cols), z(real, cols)
        pred = np.zeros(len(syn))
        pr = np.zeros(len(real))
        for f in folds:
            te = syn.case.isin(f).values
            m = Ridge(alpha=10).fit(Xs[~te], y[~te])
            pred[te] = m.predict(Xs[te])
            pr[real.case.isin(f).values] = m.predict(Xr[real.case.isin(f).values])
        out_syn[name], out_real[name] = pred, pr
        # leave-one-damage-type-out: does the combo generalise to a damage it never saw?
        lodo = np.zeros(len(syn))
        for t in TYPES:
            for f in folds:
                te = syn.case.isin(f).values
                tr = ~te & (syn.damage != t).values
                m = Ridge(alpha=10).fit(Xs[tr], y[tr])
                sel = te & (syn.damage.isin([t, "none"])).values
                lodo[sel & (syn.damage == t).values] = m.predict(Xs[sel & (syn.damage == t).values])
                lodo[te & (syn.damage == "none").values] = m.predict(Xs[te & (syn.damage == "none").values]) \
                    if t == TYPES[0] else lodo[te & (syn.damage == "none").values]
        out_syn[name + "_lodo"] = lodo
        w = Ridge(alpha=10).fit(Xs, y).coef_
        print(f"\n{name} weights:", ", ".join(f"{c}={v:+.3f}" for c, v in sorted(zip(cols, w), key=lambda t: -abs(t[1]))[:8]))
    for k, v in out_syn.items():
        syn[k] = v
    for k, v in out_real.items():
        real[k] = v
    return list(out_syn), syn, real


combos, syn, real = add_combos(syn, real)
ALL = SIG + combos
syn["neg_sev"] = -syn.severity

rows = []
for s in ALL:
    r = dict(signal=s, family=SIGNALS.get(s, ("learned",))[0])
    rho_d = within_case(syn, s, "dice_pt")
    rho_s = within_case(syn, s, "neg_sev")
    r["rho_dice_mixed"] = np.nanmean(rho_d)
    r["rho_dice_sd"] = np.nanstd(rho_d)
    r["rho_sev_mixed"] = np.nanmean(rho_s)
    r["cases_pos"] = np.nanmean(rho_d > 0)
    # realistic range: only masks whose Dice to pseudo-truth is like the real candidates' (0.75-0.95)
    real_rng = syn[(syn.dice_pt >= 0.75) & (syn.dice_pt <= 0.95)]
    r["rho_dice_realistic"] = np.nanmean(within_case(real_rng, s, "dice_pt"))
    # is the clean pseudo-truth ranked first among the 45 synthetic masks?
    top = [g.loc[g[s].idxmax(), "damage"] == "none" if g[s].notna().any() else False for _, g in syn.groupby("case")]
    r["pt_top1"] = np.mean(top)
    for t in TYPES:
        sub = syn[syn.damage.isin(["none", t])]
        r[f"T_{t}"] = np.nanmean(within_case(sub, s, "neg_sev"))
    rows.append(r)
E = pd.DataFrame(rows).sort_values("rho_dice_mixed", ascending=False)
E["catches"] = E.apply(lambda r: ", ".join(t for t in TYPES if r[f"T_{t}"] >= 0.5), axis=1)
E["wrong_way"] = E.apply(lambda r: ", ".join(t for t in TYPES if r[f"T_{t}"] <= -0.5), axis=1)
E["misses"] = E.apply(lambda r: ", ".join(t for t in TYPES if -0.5 < r[f"T_{t}"] < 0.5 or pd.isna(r[f"T_{t}"])), axis=1)
E.to_csv(f"{R}/eval_{PTK}_synthetic.csv", index=False)

# real candidates: descriptive ranking vs the subset/superset structure
rr = []
for s in ALL:
    if s.endswith("_lodo"):
        continue
    r = dict(signal=s)
    pct = real.groupby("case")[s].rank(pct=True)
    for role in ("subset", "superset", "speckle"):
        r[f"pct_{role}"] = pct[real.damage == role].mean()
    top = real.loc[real.groupby("case")[s].idxmax().dropna()]
    for role in ("subset", "superset", "speckle"):
        r[f"top_{role}"] = (top.damage == role).mean()
    r["rho_dice_pt_real"] = np.nanmean(within_case(real, s, "dice_pt"))
    rr.append(r)
RR = pd.DataFrame(rr)
RR.to_csv(f"{R}/eval_{PTK}_real.csv", index=False)

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 40)
short = {f"T_{t}": t[:8] for t in TYPES}
print(f"\n=== synthetic benchmark, PT={PTK}, {syn.case.nunique()} cases, {len(syn)} masks ===")
print(E.drop(columns=["catches", "wrong_way", "misses"]).rename(columns=short).round(2).to_string(index=False))
print(f"\n=== real candidates (descriptive; dice_pt is vs pseudo-truth, so circular) ===")
print(RR.round(2).to_string(index=False))
print("\nreal-candidate Dice to pseudo-truth by role:")
print(real.groupby("damage").dice_pt.describe().round(3))
