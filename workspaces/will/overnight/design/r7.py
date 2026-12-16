# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-learn", "tabulate"]
# ///
"""R7, the go / no-go test for the judge router. Complete judges on the same loop cases, none used to build them
(cross-fitted by fold). Main measure, fixed in the plan: quality lost (best mask's true quality minus the picked one's).
Worth having = at least a fifth less lost than Fixed. Also: bad masks accepted when 20% go to review (spot), helped/harmed.

  fixed        the by_job recipe (up to 3 checks, chosen on the other folds), one per dataset and setting
  trust        by_job fitted separately for cases whose masks agree a lot or little (median split of mean agreement)
  image        trust x image problems (noise + darkness, median split): 4 bins (= design 'situation')
  shuffled     image router with the image features shuffled between cases (control)
  calibrated   trust, then one checked case per group (sequence/volume): the check that did best on it is used on the
               rest of that group; the checked case is left out of every judge's score
  perfect      the best single check per case, using the truth (ceiling, for scale only)
"""
import sys, os
import numpy as np, pandas as pd
import compare as K
sys.path.insert(0, str(K.D.parent))
import designs as DS  # noqa

C, M, _ = K.load("loop")
M = M.merge(C[["case", "fold"]], on="case")
Ci = C.set_index("case")
S = pd.read_csv(K.D / "scores.csv.gz"); Kt = pd.read_csv(K.D / "techniques.csv")
TWO = set(Kt.technique[Kt.needs_ranges == 1])
S["setting"] = DS.setting_of(S, None)


def lost_per_case(score, q, case):
    d = pd.DataFrame(dict(s=score, q=q, c=case))  # ties are broken by the fixed jitter added to Z (same for every judge)
    return d.groupby("c").apply(lambda g: g.q.max() - g.q.iloc[int(np.argmax(g.s.values))], include_groups=False)


rows, summ = [], []
for ds in sorted(M.dataset.unique()):
    Md = M[M.dataset == ds].set_index("mask_id")
    for setting in ("two", "many"):
        sub = S[S.mask_id.isin(Md.index) & (S.setting == setting) & (S.status == "ok")]
        if sub.empty: continue
        W = sub.pivot_table(index="mask_id", columns="technique", values="value")
        W = W.loc[:, W.notna().mean() > 0.5]
        cols = list(W.columns); X = W.values; m = Md.loc[W.index]
        q, case, fold, group = m.true_quality.values, m.case.values, m.fold.values, m.group.values
        spread = pd.Series(X[:, cols.index("agree_median")]).groupby(case).transform("mean").values if "agree_median" in cols else np.zeros(len(q))
        imgp = (Ci.loc[case, "img_noise"].values + Ci.loc[case, "img_dark_share"].values * 0.1)
        rng = np.random.default_rng(7)
        cases_u = np.unique(case); perm = dict(zip(cases_u, rng.permutation(cases_u)))
        imgp_shuf = Ci.loc[[perm[c] for c in case], "img_noise"].values + Ci.loc[[perm[c] for c in case], "img_dark_share"].values * 0.1
        # the checked case per group (for calibrated); it is left out of every judge's score
        JIT = np.random.default_rng(11).random(len(q))  # one fixed tie-break per mask
        checked = {g: sorted(set(case[group == g]))[0] for g in np.unique(group)}
        is_checked = np.array([checked[g] == c for g, c in zip(group, case)])
        one_per_group = all(len(set(case[group == g])) == 1 for g in np.unique(group))
        if one_per_group:  # 3D: a group is one volume, so a checked case would be the whole volume. Needs checked blocks; not done here.
            is_checked[:] = False
        out = {k: np.full(len(q), np.nan) for k in ("fixed", "trust", "image", "shuffled", "calibrated", "perfect")}
        for f in sorted(set(fold)):
            tr, te = fold != f, fold == f
            P = DS.Prep(X[tr], q[tr], cols, TWO); Z = np.nan_to_num(P(X), nan=-6.0) + 1e-6 * JIT[:, None]
            fw = DS.forward(Z[tr], q[tr], case[tr], "pick"); out["fixed"][te] = DS.nanmean(Z[te][:, fw])

            def binned(bins):
                s = np.full(len(q), np.nan)
                for b in np.unique(bins):
                    tb = tr & (bins == b)
                    use = DS.forward(Z[tb], q[tb], case[tb], "pick") if len(set(case[tb])) >= 8 else fw
                    s[te & (bins == b)] = DS.nanmean(Z[te & (bins == b)][:, use])
                return s
            b_trust = (spread > np.median(spread[tr])).astype(int)
            out["trust"][te] = binned(b_trust)[te]
            out["image"][te] = binned(b_trust * 2 + (imgp > np.median(imgp[tr])))[te]
            out["shuffled"][te] = binned(b_trust * 2 + (imgp_shuf > np.median(imgp_shuf[tr])))[te]
            # calibrated: per group, the single check with least loss on the checked case (ties -> training record)
            Ltr = np.array([lost_per_case(Z[tr, j], q[tr], case[tr]).mean() for j in range(len(cols))])
            cal = out["trust"].copy()
            for g in np.unique(group[te]):
                sel = te & (group == g) & is_checked
                if not sel.any() or (te & (group == g) & ~is_checked).sum() == 0: continue
                lc = np.array([lost_per_case(Z[sel, j], q[sel], case[sel]).mean() for j in range(len(cols))])
                cand = np.flatnonzero(lc <= lc.min() + 1e-12); j = cand[np.argmin(Ltr[cand])]
                rest = te & (group == g)
                cal[rest] = Z[rest, j]
            out["calibrated"][te] = cal[te] if not one_per_group else np.nan
            # perfect: per case, best single check with the truth
            for c in np.unique(case[te]):
                sel = case == c
                lc = np.array([lost_per_case(Z[sel, j], q[sel], case[sel]).iloc[0] for j in range(len(cols))])
                out["perfect"][sel] = Z[sel, int(np.argmin(lc))]
        keep = ~is_checked
        L = pd.DataFrame({k: lost_per_case(v[keep], q[keep], case[keep]) for k, v in out.items() if not np.all(np.isnan(v))})
        gmap = pd.Series(group[keep], index=case[keep]).groupby(level=0).first()
        Lg = L.groupby(gmap.reindex(L.index).values).mean()
        for k in L.columns:
            diff = Lg[k] - Lg["fixed"]
            bs = [diff.sample(len(diff), replace=True, random_state=s).mean() for s in range(1000)]
            summ.append(dict(dataset=ds, setting=setting, judge=k, lost=Lg[k].mean(), vs_fixed=diff.mean(), lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5),
                             rel=diff.mean() / (Lg["fixed"].mean() + 1e-12), helped=(L[k] < L.fixed - 1e-12).mean(), harmed=(L[k] > L.fixed + 1e-12).mean(), n_groups=len(Lg)))
r = pd.DataFrame(summ)
print("### R7: quality lost per case (lower is better); vs_fixed with 95% interval by groups; rel = share of Fixed's loss\n")
print(r.round(4).to_markdown(index=False))
