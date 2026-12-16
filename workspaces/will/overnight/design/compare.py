# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "tabulate"]
# ///
"""THE FROZEN SCORER (frozen 15 Dec, 23:00). Rebuilds every number on the decision sheet from the tables in this folder.
    uv run compare.py [--part loop|sealed|labelled] [--selfcheck]
Rules: datasets weigh the same; each milling sequence / volume counts once (average inside a group first); intervals
come from redrawing groups (1000 draws, 95%); 'bad' = the worst quarter of masks in that dataset and setting (by true
quality); pick = quality lost against the best mask of the case; spot AUROC is pooled over the dataset's masks (bootstrap by group); where = share of wrong pixels in the first 10% of
area. A design is 'level' with the best if the 95% interval of the paired difference includes zero; the simplest level
design wins (order of DESIGNS).
"""
import sys
import numpy as np, pandas as pd
from pathlib import Path

import os
D = Path(os.environ["DESIGN_DIR"]).resolve() if os.environ.get("DESIGN_DIR") else Path(__file__).resolve().parent  # DESIGN_DIR: score another folder (outside data)
DESIGNS = "one_check flat by_need pillars by_job by_mistake by_region situation data_groups learned".split()
CONTROLS = "random_groups random_score image_average source_only".split()
PIXEL_KINDS = ["missing", "extra", "thick", "thin", "class"]
NB = 1000


def auroc(score, bad):
    score, bad = np.asarray(score, float), np.asarray(bad, bool)
    n1, n0 = bad.sum(), (~bad).sum()
    if n1 == 0 or n0 == 0: return np.nan
    r = pd.Series(-score).rank().values  # bad masks should have LOW scores -> high rank of -score
    return (r[bad].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def load(part="loop"):
    C = pd.read_csv(D / "cases.csv.gz"); M = pd.read_csv(D / "masks.csv.gz"); Dd = pd.read_csv(D / "designs.csv.gz")
    M = M.merge(C[["case", "dataset", "group", "part"]], on="case")
    M = M[M.part == part]
    Dd = Dd.merge(M[["mask_id", "case", "group", "true_quality"]], on="mask_id")
    return C, M, Dd


def per_group_metric(d, job):
    """One number per group for one design/job/setting/dataset. d has score, true_quality, case, group."""
    if job == "pick":
        d = d.assign(s=d.score + 1e-9 * np.random.default_rng(0).random(len(d)))
        idx = d.groupby("case").s.idxmax()
        lost = d.groupby("case").true_quality.max() - d.loc[idx].set_index("case").true_quality
        hit = (lost <= 1e-12).astype(float)
        g = d.drop_duplicates("case").set_index("case").group
        return pd.DataFrame(dict(lost=lost, hit=hit, group=g)).groupby("group")[["lost", "hit"]].mean()
    if job == "where":
        return d.groupby("group")[["score"]].mean().rename(columns={"score": "caught"})
    return None  # spot is computed across masks, see spot_metric


def spot_metric(d, cut):
    bad = d.true_quality.values < cut
    a = auroc(d.score.values, bad)
    acc = d.score.values >= np.quantile(d.score.values, 0.2)  # 20% with the lowest score go to review
    wrong_acc = bad[acc].mean() if acc.any() else np.nan
    return a, wrong_acc


def boot_groups(groups, rng):
    g = np.asarray(sorted(set(groups)))
    return rng.choice(g, len(g), replace=True)


def table(Dd, M, job, setting, seed=0):
    """Returns per design: overall and per-dataset metric with intervals, plus bootstrap draws for pairwise tests."""
    rng = np.random.default_rng(seed)
    sub = Dd[(Dd.job == job) & (Dd.setting == setting)]
    dsets = sorted(sub.dataset.unique())
    res, draws = {}, {}
    cuts = {ds: M[M.dataset == ds].true_quality.quantile(0.25) for ds in dsets}
    groups = {ds: sorted(sub[sub.dataset == ds].group.unique()) for ds in dsets}
    bidx = {ds: [boot_groups(groups[ds], rng) for _ in range(NB)] for ds in dsets}
    for des in DESIGNS + CONTROLS:
        row, dr = {}, np.zeros((NB, len(dsets)))
        for k, ds in enumerate(dsets):
            d = sub[(sub.design == des) & (sub.dataset == ds)]
            if d.empty: row[ds] = np.nan; dr[:, k] = np.nan; continue
            if job == "spot":
                a, w = spot_metric(d, cuts[ds]); row[ds] = a; row[ds + "_wrong_accept20"] = w
                sv, bv = d.score.values, d.true_quality.values < cuts[ds]
                byg = {g: np.flatnonzero(d.group.values == g) for g in groups[ds]}
                for b in range(NB):
                    ii = np.concatenate([byg[g] for g in bidx[ds][b] if g in byg])
                    dr[b, k] = auroc(sv[ii], bv[ii])
            else:
                pg = per_group_metric(d, job); col = pg.columns[0]
                row[ds] = pg[col].mean()
                if job == "pick": row[ds + "_hit"] = pg.hit.mean()
                v = pg[col]
                for b in range(NB):
                    dr[b, k] = v.reindex(bidx[ds][b]).mean()
        vals = [row[ds] for ds in dsets]
        row["overall"] = np.nanmean(vals) if not all(np.isnan(vals)) else np.nan
        ov = np.nanmean(dr, 1)
        row["lo"], row["hi"] = np.nanpercentile(ov, [2.5, 97.5]) if not np.all(np.isnan(ov)) else (np.nan, np.nan)
        res[des], draws[des] = row, ov
    better = (lambda a, b: a < b) if job == "pick" else (lambda a, b: a > b)
    valid = [d for d in DESIGNS if not np.isnan(res[d]["overall"])]
    best = min(valid, key=lambda d: res[d]["overall"]) if job == "pick" else max(valid, key=lambda d: res[d]["overall"])
    for des in DESIGNS + CONTROLS:
        diff = draws[des] - draws[best]
        lo, hi = np.nanpercentile(diff, [2.5, 97.5]) if not np.all(np.isnan(diff)) else (np.nan, np.nan)
        res[des]["diff_lo"], res[des]["diff_hi"] = lo, hi
        res[des]["level"] = bool(lo <= 0 <= hi) if des in DESIGNS else False
    winner = next(d for d in DESIGNS if res[d]["level"])
    return pd.DataFrame(res).T, best, winner, dsets


def reasons(Dd, M):
    """D7: how often the named reason is the mask's real main mistake (bad masks, spot job, one and several masks)."""
    errs = M.set_index("mask_id")[[f"err_{k}" for k in PIXEL_KINDS]].fillna(0)
    main = errs.idxmax(axis=1).str[4:]
    out = []
    for (des, setting), d in Dd[Dd.job == "spot"].groupby(["design", "setting"]):
        if des not in DESIGNS: continue
        cut = d.groupby("dataset").true_quality.transform(lambda x: x.quantile(0.25))
        bad = d[d.true_quality < cut]
        if bad.empty: continue
        truth = main.reindex(bad.mask_id).values
        r = {"design": des, "setting": setting, "n_bad": len(bad)}
        for ds, b in bad.groupby("dataset"):
            t = main.reindex(b.mask_id).values
            commonest = pd.Series(t).mode().iloc[0]
            r[ds] = (b.reason_kind.values == t).mean(); r[ds + "_commonest"] = (t == commonest).mean()
        out.append(r)
    # added 16 Dec 00:50 (a new row, nothing else changed): the reason named by comparing the mask with the vote of the other
    # masks (label-free est_err_* columns), for bad masks, several masks
    est = [f"est_err_{k}" for k in PIXEL_KINDS]
    if all(c in M for c in est):
        Ms = M.set_index("mask_id")
        cut = M.groupby("dataset").true_quality.transform(lambda x: x.quantile(0.25))
        bad = M[M.true_quality < cut]
        r = {"design": "vote_kinds", "setting": "many", "n_bad": len(bad)}
        for ds, b in bad.groupby("dataset"):
            t = main.reindex(b.mask_id).values
            e = Ms.loc[b.mask_id, est].fillna(0).idxmax(axis=1).str[8:].values
            r[ds] = (e == t).mean(); r[ds + "_commonest"] = (t == pd.Series(t).mode().iloc[0]).mean()
        out.append(r)
    return pd.DataFrame(out)


def pillars_vs_random(D_):
    rg = pd.read_csv(D / "random_groups.csv")
    if rg.empty: return None
    return rg


def main():
    part = sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "loop"
    C, M, Dd = load(part)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    for job, settings in (("pick", ("two", "many")), ("spot", ("zero", "two", "many")), ("where", ("zero", "two", "many"))):
        for setting in settings:
            if Dd[(Dd.job == job) & (Dd.setting == setting)].empty: continue
            t, best, winner, dsets = table(Dd, M, job, setting)
            metric = {"pick": "quality lost (lower is better)", "spot": "AUROC for the worst quarter", "where": "share of wrong pixels in the first 10% of area"}[job]
            print(f"\n### job {job}, {setting} other masks: {metric}. Best {best}; simplest level with it: **{winner}**\n")
            cols = ["overall", "lo", "hi"] + dsets + [c for c in t.columns if c.endswith("_hit") or c.endswith("wrong_accept20")] + ["diff_lo", "diff_hi", "level"]
            print(t[cols].astype(float).round(4 if job == "pick" else 3).to_markdown())
    r = reasons(Dd, M)
    if not r.empty:
        print("\n### D7: the named reason is the real main mistake (bad masks)\n")
        print(r.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
