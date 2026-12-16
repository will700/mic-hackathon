# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-learn"]
# ///
"""Score every judge design (test A1) on every mask, from the design tables. Writes design/designs.csv.gz and
design/random_groups.csv. Every choice (technique, direction, setting, recipe, forest) is fitted on the training folds of
the loop part of that dataset and applied to the left-out fold; sealed and labelled masks get the fit on all loop masks.

Designs: see docs/notes/2026-12-15-judge-design-decision.md. Jobs: pick (best mask of a case), spot (bad mask, score
higher = better mask), where (share of the mask's wrong pixels in the first 10% of the image area it sends a person to).
Settings of n_others: 0, 2, and all other masks of the case.
"""
import os, sys, zlib
import numpy as np, pandas as pd
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, os.environ.get("DESIGN_DIR", "design"))
DESIGNS = "one_check flat by_need pillars by_job by_mistake by_region situation data_groups learned random_groups random_score image_average source_only".split()
KINDS2 = {"shape_area": ("extra", "missing"), "shape_thick": ("thick", "thin"), "shape_rough": ("thick", "thin"), "agree_size": ("extra", "missing")}
N_RANDOM = int(os.environ.get("N_RANDOM", 200))
NOMAP_ONE = ["fit_edge", "fit_self", "cond_dark", "shape_frag", "shape_zjump", "shape_layer"]
MAP_OTHERS = ["agree_median", "agree_vote", "agree_fitw"]


def load():
    C = pd.read_csv(f"{D}/cases.csv.gz"); M = pd.read_csv(f"{D}/masks.csv.gz"); K = pd.read_csv(f"{D}/techniques.csv")
    S = pd.read_csv(f"{D}/scores.csv.gz")
    full = os.path.join(HERE, "../../../data/_work/overnight", "regions_full" + ("_outside" if "outside" in D else "") + ".csv.gz")
    G = pd.read_csv(full if os.path.exists(full) and os.environ.get("DESIGN_DIR", "design") in ("design", "design_outside") else f"{D}/regions.csv.gz")  # the full table when on the workstation
    M = M.merge(C[["case", "dataset", "group", "fold", "part"]], on="case")
    return C, M, K, S, G


def setting_of(S, M):
    """n_others label per row: 0, 'two' (2), 'many' (the case's full set)."""
    mx = S.groupby("mask_id").n_others.transform("max")
    lab = np.where(S.n_others == 0, "zero", np.where((S.n_others == 2) & (mx > 2), "two", "many"))
    return pd.Series(lab, index=S.index)


def spearman(a, b):
    ok = ~(np.isnan(a) | np.isnan(b))
    if ok.sum() < 5 or np.nanstd(a[ok]) == 0: return 0.0
    r = spearmanr(a[ok], b[ok]).statistic
    return 0.0 if np.isnan(r) else float(r)


class Prep:
    """Fitted on training masks: centre, scale and direction per technique."""
    def __init__(s, X, q, cols, two_sided):
        s.cols = cols; s.med = np.nanmedian(X, 0); iqr = np.nanpercentile(X, 75, 0) - np.nanpercentile(X, 25, 0)
        s.iqr = np.where(np.isnan(iqr) | (iqr <= 0), np.nanstd(X, 0) + 1e-9, iqr); s.iqr = np.where(np.isnan(s.iqr), 1, s.iqr)
        s.ts = np.array([c in two_sided for c in cols])
        Z = s._z(X); s.sign = np.array([np.sign(spearman(Z[:, j], q)) or 1.0 for j in range(len(cols))])

    def _z(s, X):
        Z = (X - s.med) / s.iqr
        Z[:, s.ts] = -np.abs(Z[:, s.ts])
        return np.clip(Z, -6, 6)

    def __call__(s, X):
        return s._z(X) * s.sign


def job_objective(score, q, case, job):
    if job == "pick":
        df = pd.DataFrame(dict(s=score + 1e-9 * np.random.default_rng(0).random(len(score)), q=q, c=case))
        lost = df.groupby("c").apply(lambda g: g.q.max() - g.q.iloc[int(np.argmax(g.s.values))], include_groups=False)
        return -float(lost.mean())
    return spearman(score, q)


def nanmean(A, axis=1):
    with np.errstate(all="ignore"):
        return np.where(np.all(np.isnan(A), axis), 0.0, np.nanmean(A, axis))


def group_mean(Z, groups, how="mean"):
    G = np.stack([nanmean(Z[:, idx]) for idx in groups if len(idx)], 1)
    return G.mean(1) if how == "mean" else G.min(1)


def forward(Z, q, case, job, maxk=3):
    chosen, best = [], -np.inf
    for _ in range(maxk):
        cand = [(job_objective(nanmean(Z[:, chosen + [j]]), q, case, job), j) for j in range(Z.shape[1]) if j not in chosen]
        if not cand: break
        val, j = max(cand)
        if val <= best + 1e-4: break
        chosen.append(j); best = val
    return chosen or [0]


def reason_from(Zrow, cols, use, raw_row, med):
    if not len(use): return "none"
    j = use[int(np.nanargmin(np.where(np.isnan(Zrow[use]), np.inf, Zrow[use])))] if not np.all(np.isnan(Zrow[use])) else use[0]
    t = cols[j]
    if t in KINDS2:
        return KINDS2[t][0] if raw_row[j] > med[j] else KINDS2[t][1]
    return KMETA[t]


def run_dataset(ds, M, S, G, K, C):
    out, rnd = [], []
    Md = M[M.dataset == ds].set_index("mask_id")
    Sd = S[S.mask_id.isin(Md.index)].copy(); Sd["setting"] = setting_of(Sd, Md)
    cinfo = C.set_index("case")
    for setting in ("zero", "two", "many"):
        W = Sd[Sd.setting == setting].pivot_table(index="mask_id", columns="technique", values="value", aggfunc="first")
        if W.empty: continue
        st = Sd[Sd.setting == setting].pivot_table(index="mask_id", columns="technique", values="status", aggfunc="first")
        W = W.where(st == "ok")
        W = W.loc[:, W.notna().mean() > 0.5]  # techniques that apply here
        cols = list(W.columns); X = W.values.astype(float)
        nmap = Sd[Sd.setting == setting].groupby("mask_id").n_others.first()
        mids = W.index; mm = Md.loc[mids]
        q = mm.true_quality.values.astype(float); case = mm.case.values; fold = mm.fold.values; part = mm.part.values
        pil = {p: [j for j, c in enumerate(cols) if KP[c] == p] for p in ("image_fit", "physics", "disagreement")}
        need = {p: [j for j, c in enumerate(cols) if KN[c] == p] for p in ("mask", "mask_image", "others")}
        kinds = sorted({KMETA[c] for c in cols})
        # region table for this setting
        mapcols = [c for c in (NOMAP_ONE + (MAP_OTHERS if setting == "many" else [])) if f"t_{c}" in G and c in cols]
        Gd = G[G.mask_id.isin(mids)].copy()
        for c in mapcols:
            p95 = np.nanpercentile(Gd[f"t_{c}"], 95) or 1.0
            Gd[f"n_{c}"] = Gd[f"t_{c}"] / (p95 + 1e-9)
        Gd["_wrong"] = Gd.wrong_share * Gd.pixels if "wrong_share" in Gd else np.nan
        Gd = Gd.merge(mm[["n_pixels", "n_wrong"]], left_on="mask_id", right_index=True, how="left")
        Gd["_row"] = Gd.mask_id.map({m: i for i, m in enumerate(mids)})
        # by_region at mask level: suspicion of each region (mean of the normalised maps), added up by size
        if len(Gd) and mapcols:
            Gd["_susp"] = nanmean(np.stack([Gd[f"n_{c}"].values for c in mapcols], 1))
            agg = (Gd._susp * Gd.pixels).groupby(Gd._row).sum() / Gd.groupby("_row").n_pixels.first()
            region_score = -agg.reindex(range(len(mids))).fillna(0).values
        else:
            region_score = np.zeros(len(mids))
        folds = sorted(set(fold[part == "loop"]))
        targets = [(f, (part == "loop") & (fold != f), (part == "loop") & (fold == f)) for f in folds] + [(-1, part == "loop", part != "loop")]
        res = {d: {j: np.full(len(mids), np.nan) for j in ("pick", "spot", "where")} for d in DESIGNS}
        reasons = {d: np.array(["none"] * len(mids), dtype=object) for d in DESIGNS}
        rg_metric = []
        for f, tr, te in targets:
            if te.sum() == 0 or tr.sum() < 10: continue
            P = Prep(X[tr], q[tr], cols, TWO); Z = P(X); Ztr = Z[tr]
            jobs = ["spot", "pick"] if setting != "zero" else ["spot"]
            for job in jobs:
                obj = lambda sc: job_objective(sc, q[tr], case[tr], job)
                # one_check
                best = int(np.argmax([obj(Ztr[:, j]) for j in range(len(cols))]))
                sc = {"one_check": (Z[:, best], [best])}
                sc["flat"] = (nanmean(Z), list(range(len(cols))))
                sc["by_need"] = (group_mean(Z, need.values()), list(range(len(cols))))
                how = max(("mean", "min"), key=lambda h: obj(group_mean(Ztr, pil.values(), h)))
                sc["pillars"] = (group_mean(Z, pil.values(), how), list(range(len(cols))))
                fw = forward(Ztr, q[tr], case[tr], job); sc["by_job"] = (nanmean(Z[:, fw]), fw)
                kg = [[j for j, c in enumerate(cols) if KMETA[c] == k] for k in kinds]
                sc["by_mistake"] = (group_mean(Z, kg, "min"), list(range(len(cols))))
                # situation: image problems x shared mistakes, median split on training cases
                imgp = (cinfo.loc[case, "img_noise"].values / np.median(cinfo.loc[case[tr], "img_noise"].values)
                        + cinfo.loc[case, "img_dark_share"].values / (np.median(cinfo.loc[case[tr], "img_dark_share"].values) + 1e-9))
                b1 = imgp > np.median(imgp[tr])
                if "agree_median" in cols:
                    spread = pd.Series(X[:, cols.index("agree_median")]).groupby(case).transform("mean").values
                    b2 = spread > np.nanmedian(spread[tr])
                else:
                    b2 = np.zeros(len(q), bool)
                bins = b1.astype(int) * 2 + b2.astype(int)
                s_sit = sc["by_job"][0].copy()
                for b in np.unique(bins):
                    tb = tr & (bins == b)
                    if len(set(case[tb])) >= 8:
                        fwb = forward(Z[tb], q[tb], case[tb], job); s_sit[bins == b] = nanmean(Z[bins == b][:, fwb])
                sc["situation"] = (s_sit, fw)
                # data groups: 3 clusters of techniques by correlation on training masks
                from scipy.cluster.hierarchy import fcluster, linkage
                Cr = pd.DataFrame(Ztr).corr(method="spearman").fillna(0).values
                dist = 1 - np.abs(Cr[np.triu_indices(len(cols), 1)])
                lab = fcluster(linkage(dist, "average"), 3, "maxclust") if len(cols) > 3 else np.arange(len(cols))
                sc["data_groups"] = (group_mean(Z, [list(np.flatnonzero(lab == k)) for k in np.unique(lab)]), list(range(len(cols))))
                # learned
                from sklearn.ensemble import RandomForestRegressor
                rf = RandomForestRegressor(200, min_samples_leaf=5, random_state=0, n_jobs=4).fit(np.nan_to_num(Ztr), q[tr])
                sc["learned"] = (rf.predict(np.nan_to_num(Z)), list(range(len(cols))))
                # random groups
                rng = np.random.default_rng(zlib.crc32(f"{ds}{setting}{f}{job}".encode()))
                acc = np.zeros(len(q))
                for r in range(N_RANDOM):
                    lab = rng.integers(0, 3, len(cols))
                    s_r = group_mean(Z, [list(np.flatnonzero(lab == k)) for k in range(3)])
                    acc += s_r / N_RANDOM
                    if f == -1: continue
                    rg_metric.append(dict(dataset=ds, setting=setting, fold=f, job=job, draw=r, value=job_objective(s_r[te], q[te], case[te], job)))
                sc["random_groups"] = (acc, list(range(len(cols))))
                sc["random_score"] = (rng.random(len(q)), [])
                sc["by_region"] = (region_score, [cols.index(c) for c in mapcols])
                CHOICES.append(dict(dataset=ds, setting=setting, fold=f, job=job, one_check=cols[best], by_job="+".join(cols[j] for j in fw),
                                    pillars_how=how, one_check_sign=float(P.sign[best]),
                                    signs=";".join(f"{c}:{int(x)}" for c, x in zip(cols, P.sign))))
                sc["image_average"] = (pd.Series(sc["flat"][0]).groupby(case).transform("mean").values, list(range(len(cols))))
                src = (mm.source + "|" + mm.recipe).values
                means = pd.Series(q[tr]).groupby(src[tr]).mean()
                sc["source_only"] = (pd.Series(src).map(means).fillna(np.nanmean(q[tr])).values, [])
                for d, (s, use) in sc.items():
                    res[d][job][te] = s[te]
                    if job == "spot":
                        for i in np.flatnonzero(te):
                            reasons[d][i] = reason_from(Z[i], cols, use, X[i], P.med) if d != "by_mistake" else \
                                kinds[int(np.argmin([np.nanmean(Z[i, g]) if len(g) and not np.all(np.isnan(Z[i, g])) else np.inf for g in kg]))]
                        if d == "one_check" and f == -1: pass
                if job == "spot":
                    use_sets = {d: u for d, (s, u) in sc.items()}
            # where: regions ordered by each design's own maps
            if len(Gd) and mapcols:
                Gte = Gd[te[Gd._row.values]]
                N = np.stack([Gte[f"n_{c}"].values for c in mapcols], 1)
                ci = {c: k for k, c in enumerate(mapcols)}
                def pick_cols(use):
                    return [ci[cols[j]] for j in use if cols[j] in ci]
                susp = {}
                for d in DESIGNS:
                    if d == "random_score": susp[d] = np.random.default_rng(1).random(len(Gte)); continue
                    if d == "by_region": susp[d] = nanmean(N); continue
                    if d == "pillars":
                        ps = [pick_cols(pil[p]) for p in pil]; ps = [p for p in ps if p]
                        susp[d] = np.max(np.stack([nanmean(N[:, p]) for p in ps], 1), 1) if ps else -Gte.border_distance.values; continue
                    if d == "by_mistake":
                        ks = [pick_cols([j for j, c in enumerate(cols) if KMETA[c] == k]) for k in kinds]; ks = [k for k in ks if k]
                        susp[d] = np.max(np.stack([nanmean(N[:, k]) for k in ks], 1), 1) if ks else -Gte.border_distance.values; continue
                    pc = pick_cols(use_sets.get(d, []))
                    susp[d] = nanmean(N[:, pc]) if pc else -Gte.border_distance.values
                for d, s in susp.items():
                    g = pd.DataFrame(dict(r=Gte._row.values, s=s + 1e-9 * np.random.default_rng(2).random(len(s)), px=Gte.pixels.values, w=Gte._wrong.values,
                                          npx=Gte.n_pixels.values, nw=Gte.n_wrong.values))
                    for r, gg in g.groupby("r"):
                        gg = gg.sort_values("s", ascending=False)
                        budget = 0.10 * gg.npx.iloc[0]
                        take = gg[gg.px.cumsum() <= budget + gg.px.iloc[0] * 0.5]
                        nw = gg.nw.iloc[0]
                        res[d]["where"][r] = np.nan if np.isnan(nw) else 1.0 if nw == 0 else float(np.nansum(take.w) / nw)
        for d in DESIGNS:
            for job in ("pick", "spot", "where"):
                if job == "pick" and setting == "zero": continue
                v = res[d][job]
                for i in np.flatnonzero(~np.isnan(v)):
                    out.append(dict(design=d, job=job, n_others=int(nmap[mids[i]]), mask_id=mids[i], fold=int(fold[i]), score=float(v[i]),
                                    reason_kind=reasons[d][i], setting=setting, dataset=ds))
        rnd += rg_metric
    return out, rnd


CHOICES = []


def main():
    global KP, KN, KMETA, TWO
    C, M, K, S, G = load()
    KP = dict(zip(K.technique, K.pillar)); KN = dict(zip(K.technique, K.by_need)); KMETA = dict(zip(K.technique, K.kind))
    TWO = set(K.technique[K.needs_ranges == 1])
    out, rnd = [], []
    for ds in sorted(M.dataset.unique()):
        o, r = run_dataset(ds, M, S, G, K, C); out += o; rnd += r
        print(ds, len(o), "design rows", flush=True)
    Dd = pd.DataFrame(out); Dd["score"] = Dd.score.round(6)
    Dd.to_csv(f"{D}/designs.csv.gz", index=False)
    pd.DataFrame(rnd).to_csv(f"{D}/random_groups.csv", index=False)
    pd.DataFrame(CHOICES).to_csv(f"{D}/choices.csv", index=False)


if __name__ == "__main__":
    main()
