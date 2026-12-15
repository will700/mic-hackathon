# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "pandas", "tabulate"]
# ///
"""Score every signal on the synthetic-damage benchmark (no ground truth involved).

Orientation (+1: higher = predicted better, -1: lower = better) is fixed A PRIORI below, before looking at results.
Writes OUT/eval_*.csv and prints markdown tables used in RESULTS.md.
"""
import json
import sys

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import OUT

FAMILY_ORIENT = {
    # agreement
    "mean_dice": ("agreement", 1), "mean_dice_excl_nn": ("agreement", 1), "median_dice": ("agreement", 1),
    "dice_loo_majority": ("agreement", 1), "dice_loo_vote3": ("agreement", 1), "dice_loo_union": ("agreement", 1),
    "support": ("agreement", 1), "coverage": ("agreement", 1), "containment": ("agreement", 1),
    "dice_loo_staple": ("agreement", 1), "staple_sens_spec": ("agreement", 1), "vol": ("size", 1),
    # image fit
    "fisher_int": ("image", 1), "otsu_int": ("image", 1), "bhatt_int": ("image", 1), "fisher_tex": ("image", 1),
    "otsu_tex": ("image", 1), "edge_grad": ("image", 1), "edge_step": ("image", 1),
    # image + agreement (learned per volume)
    "clf_unan_disputed": ("learned", 1), "clf_unan_softdice": ("learned", 1), "clf_maj_softdice": ("learned", 1),
    "clf_maj_disputed": ("learned", 1), "cnn_softdice": ("learned", 1), "cnn_disputed": ("learned", 1),
    # geometry
    "surf_vol": ("geometry", -1), "flat_face": ("geometry", -1), "curv_std": ("geometry", -1),
    "sphere_cap": ("geometry", -1), "log_comps": ("geometry", -1), "log_holes": ("geometry", -1),
    "largest_frac": ("geometry", 1), "flicker": ("geometry", -1), "skel_end": ("geometry", -1),
    "skel_branch": ("geometry", -1), "mean_depth": ("geometry", 1), "geom_outlier": ("geometry+agr", -1),
}
SIGNALS = list(FAMILY_ORIENT)
ODD = {"WL006", "WL007"}


def load_all():
    rows = []
    for f in sorted((OUT / "signals").glob("*.jsonl")):
        rows += [json.loads(l) for l in f.read_text().splitlines()]
    df = pd.DataFrame(rows)
    cr = []
    for f in sorted((OUT / "cnn").glob("*.jsonl")):
        cr += [json.loads(l) for l in f.read_text().splitlines()]
    if cr:
        df = df.merge(pd.DataFrame(cr), on=["case", "group", "id"], how="left")
    for s in SIGNALS:
        if s not in df:
            df[s] = np.nan
        df[s] = df[s].astype(float) * FAMILY_ORIENT[s][1]  # oriented: higher = predicted better
    return df


def sp(x, y):
    ok = ~(np.isnan(x) | np.isnan(y))
    if ok.sum() < 4 or np.nanstd(x[ok]) == 0:
        return np.nan
    return spearmanr(x[ok], y[ok])[0]


def set_eval(df, group, signals):
    out = {}
    d = df[df.group == group]
    for s in signals:
        rhos, hits, rh_norm = [], [], []
        for case, g in d.groupby("case"):
            r = sp(g[s].values, g.dice_pt.values)
            rhos.append(r)
            if g[s].notna().all():
                hits.append(float(g.dice_pt.values[np.argmax(g[s].values)] == g.dice_pt.max()))
            if case not in ODD:
                rh_norm.append(r)
        out[s] = {"rho": np.nanmean(rhos), "rho_sd": np.nanstd(rhos), "rho_no_odd": np.nanmean(rh_norm),
                  "top1": np.mean(hits) if hits else np.nan}
    return pd.DataFrame(out).T


def pertype_eval(df, signals):
    d = df[df.group == "pertype"].copy()
    types = [t for t in d.type.unique() if t != "none"]
    res = {}
    for t in types:
        for s in signals:
            rh = []
            for case, g in d.groupby("case"):
                gg = g[(g.type == t) | (g.type == "none")]
                rh.append(sp(gg[s].values, -gg.sev.values))
            res[(s, t)] = np.nanmean(rh)
    M = pd.Series(res).unstack()
    # cross-type ranking among all 76 pertype masks vs Dice to PT
    pooled = {s: np.nanmean([sp(g[s].values, g.dice_pt.values) for _, g in d.groupby("case")]) for s in signals}
    return M, pd.Series(pooled)


def composite(df, chosen):
    """Rank-average of chosen oriented signals within each (case, group)."""
    df = df.copy()
    df["composite"] = df.groupby(["case", "group"])[chosen].rank(pct=True).mean(axis=1)
    return df


def main():
    df = load_all()
    print("cases:", df.case.nunique(), "rows:", len(df))
    ind = set_eval(df, "indep", SIGNALS)
    par = set_eval(df, "paired", SIGNALS)
    M, pooled = pertype_eval(df, SIGNALS)
    # choose composite members on the INDEP set only (top 5 by rho, at most 2 per family), check on paired + pertype
    order = ind.rho.sort_values(ascending=False).index
    chosen, fam_count = [], {}
    for s in order:
        f = FAMILY_ORIENT[s][0]
        if fam_count.get(f, 0) < 2 and not np.isnan(ind.rho[s]):
            chosen.append(s); fam_count[f] = fam_count.get(f, 0) + 1
        if len(chosen) == 5:
            break
    df2 = composite(df, chosen)
    for name, frame in (("indep", ind), ("paired", par)):
        frame.loc["composite"] = set_eval(df2, name, ["composite"]).loc["composite"]
    M2, pooled2 = pertype_eval(df2, ["composite"])
    M = pd.concat([M, M2]); pooled = pd.concat([pooled, pooled2])
    FAMILY_ORIENT["composite"] = ("composite", 1)
    tab = pd.DataFrame({
        "family": [FAMILY_ORIENT[s][0] for s in ind.index],
        "rho_indep": ind.rho, "sd_indep": ind.rho_sd, "rho_paired": par.rho, "rho_paired_no_odd": par.rho_no_odd,
        "top1_indep": ind.top1, "top1_paired": par.top1, "rho_pertype_pooled": pooled.reindex(ind.index),
    })
    caught = M.apply(lambda r: ", ".join(c for c in M.columns if r[c] >= 0.6), axis=1)
    missed = M.apply(lambda r: ", ".join(c for c in M.columns if r[c] <= 0.2), axis=1)
    tab["caught (rho>=0.6)"] = caught.reindex(tab.index)
    tab["missed/reversed (rho<=0.2)"] = missed.reindex(tab.index)
    tab = tab.sort_values("rho_indep", ascending=False)
    tab.to_csv(OUT / "eval_signals.csv")
    M.to_csv(OUT / "eval_pertype_matrix.csv")
    (OUT / "composite_members.json").write_text(json.dumps(chosen))
    pd.set_option("display.width", 250)
    print("composite members (chosen on indep):", chosen)
    print(tab.round(2).to_markdown())
    print(M.round(2).to_markdown())

    # real candidates: descriptive
    real = df2[df2.group == "real"]
    desc = {}
    for s in SIGNALS + ["composite"]:
        rv, rm = [], []
        for case, g in real.groupby("case"):
            rv.append(sp(g[s].values, g["vol"].values))
            rm.append(sp(g[s].values, g["mean_dice"].values))
        desc[s] = {"rho_with_vol_real": np.nanmean(rv), "rho_with_mean_dice_real": np.nanmean(rm)}
    D = pd.DataFrame(desc).T
    D.to_csv(OUT / "eval_real_descriptive.csv")
    print(D.round(2).to_markdown())
    # composite top pick per real case, and pair-partner check
    picks = real.loc[real.groupby("case")["composite"].idxmax(), ["case", "id", "vol"]]
    picks.to_csv(OUT / "real_composite_picks.csv", index=False)
    real[["case", "id"] + SIGNALS + ["composite"]].to_csv(OUT / "real_signals.csv", index=False)
    print(picks.to_markdown())


if __name__ == "__main__":
    main()
