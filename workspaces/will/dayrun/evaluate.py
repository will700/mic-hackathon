# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""Day-run evaluator: every label-free check against true quality, on the masks we were given first, then our own masks.

usage: uv run evaluate.py [CHECK_PREFIX ...]       (default: all checks found)   writes report.md beside it
Checks come from (all 'higher = better mask'):
  data/_work/dayrun/e1/{model}/{case}.json      E1 (SAM2, micro-sam)          -> {model}_{check}
  data/_work/dayrun/{exp}/{case}.json            later experiments, same layout -> {exp}_{check}   (files: {"masks": {mask_id: {check: v}}})
  data/_work/dayrun/base/{case}.json             overnight one-mask checks + plain agreement on the GIVEN 3D masks
  workspaces/will/overnight/design/scores.csv.gz overnight one-mask checks on our own masks and the given lamella models (n_others = 0)
Truth (read only here): lamella = pixel agreement with the corrected (proofread) mask; 3D = Dice with the vote of the given candidates
(the caveat: the vote contains the given mask itself); SynapseNet = Dice with the real label. Labelled 3D volumes are left out
(they are for the shortlist at the end: FINAL=1 scores only them).
Rules (as the overnight scorer): bad = worst quarter of the masks in that setting; AUROC pooled; each milling sequence / volume counts
once in the intervals (1000 redraws of groups, 95%); 'rank' = Spearman inside a case, averaged per group then over groups.
"""
import glob, json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../../.."))
DW = os.path.join(REPO, "data/_work/dayrun"); OW = os.path.join(REPO, "data/_work/overnight")
FINAL = os.environ.get("FINAL") == "1"
TRUTH_CACHE = os.path.join(DW, "truth.csv")
ONE_SIDED = ["fit_fisher", "fit_tex", "fit_edge", "fit_self", "cond_dark", "shape_frag", "shape_zjump", "shape_layer"]
LRECIPES = ["l_s0", "l_s1", "l_short", "l_small", "l_lowres", "l_8bit", "l_few", "l_noaug"]


def truth_table():
    """true quality of every mask the day run scores (cached; recomputed when new cases appear)"""
    sys.path.insert(0, os.path.join(HERE, "e1"))
    from sam_checks import lamella, volume, cases  # noqa
    old = pd.read_csv(TRUTH_CACHE) if os.path.exists(TRUTH_CACHE) else pd.DataFrame(columns=["case"])
    T1 = json.load(open(f"{OW}/t1/split.json")); rows = []
    for ds in os.environ.get("DATASETS", "lamella vesicle placenta synapse").split():
        for c in cases(ds):
            if c in set(old.case): continue
            if ds == "lamella":
                img, masks = lamella(c); t = masks[f"{c}/proofread"][1]
                for k, (s, m) in masks.items():
                    rows.append(dict(case=c, mask_id=k, source=s, dataset=ds, part="loop", quality=float((m == t).mean())))
                continue
            z = np.load(f"{OW}/t1/cache/{c}.npz"); sh = tuple(z["shape"])
            vote = np.unpackbits(z["vote"], axis=-1)[..., : sh[-1]] > 0
            img, masks = volume(c, ds)
            for k, (s, m) in masks.items():
                m = m > 0; d = 2 * (m & vote).sum() / max(m.sum() + vote.sum(), 1)
                rows.append(dict(case=c, mask_id=k, source=s, dataset=ds, part=T1[c]["part"], quality=float(d)))
    if rows:
        old = pd.concat([old, pd.DataFrame(rows)]); old.to_csv(TRUTH_CACHE, index=False)
    return old


_GT = {}
def real_dice(c, mid, ds):
    import tifffile
    sys.path.insert(0, os.path.join(HERE, "e1")); from sam_checks import volume  # noqa
    if c not in _GT:
        if ds == "vesicle":
            g = tifffile.imread(f"{REPO}/data/cryoet/CryoET_Synaptic_Vesicle/sample_groundtruth/{c}_gt.tiff") > 0
        else:
            g = tifffile.imread(f"{REPO}/data/placenta/Hackathon/sample_groundtruth/{c}_gt.tif") > 0
            g = g.reshape(256, 2, 256, 2, 256, 2).mean((1, 3, 5)) >= 0.5
        _GT.clear(); _GT[c] = (g, {k: m > 0 for k, (s, m) in volume(c, ds)[1].items()})
    g, M = _GT[c]; m = M[mid]
    return float(2 * (m & g).sum() / max(m.sum() + g.sum(), 1))


def load_checks():
    rows = []
    for d in sorted(glob.glob(f"{DW}/*/")):
        exp = os.path.basename(d.rstrip("/"))
        if exp in ("pairs",): continue
        if exp == "base":
            for f in glob.glob(f"{d}*.json"):
                for k, v in json.load(open(f)).items():
                    rows += [(k, n, x) for n, x in v.items() if (n in ONE_SIDED or n == "agree_median") and x is not None]
            continue
        subs = [s for s in glob.glob(f"{d}*/") ] if exp == "e1" else [d]
        for s in subs:
            pre = os.path.basename(s.rstrip("/"))
            for f in glob.glob(f"{s}*.json"):
                j = json.load(open(f))
                if not isinstance(j, dict) or "masks" not in j: continue   # other caches (e22 to e26: verdict runs, not per-mask checks)
                for k, v in j["masks"].items():
                    rows += [(k, f"{pre}_{n}", x) for n, x in v.items() if isinstance(x, (int, float)) and np.isfinite(x)]
    X = pd.DataFrame(rows, columns=["mask_id", "check", "value"])
    S = pd.read_csv(f"{REPO}/workspaces/will/overnight/design/scores.csv.gz").query("n_others == 0 and technique in @ONE_SIDED and status == 'ok'")
    S = S[["mask_id", "technique", "value"]].rename(columns={"technique": "check"})
    S = S[~S.mask_id.isin(X[X.check.isin(ONE_SIDED)].mask_id)]   # base/ (given 3D) wins where both exist; they never overlap anyway
    return pd.concat([X, S]).drop_duplicates(["mask_id", "check"]).pivot(index="mask_id", columns="check", values="value")


def auroc(score, bad):
    score, bad = np.asarray(score, float), np.asarray(bad, bool)
    n1, n0 = bad.sum(), (~bad).sum()
    if n1 == 0 or n0 == 0: return np.nan
    r = pd.Series(-score).rank().values
    return (r[bad].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def spearman_case(v, q):
    if len(v) < 3 or np.nanstd(v) == 0 or np.std(q) == 0: return np.nan
    return pd.Series(v).rank().corr(pd.Series(q).rank())


def boot_groups(groups, nb=1000, seed=0):
    u = np.unique(groups); rng = np.random.default_rng(seed); ix = {k: np.flatnonzero(groups == k) for k in u}
    return [np.concatenate([ix[k] for k in rng.choice(u, len(u))]) for _ in range(nb)]


def fmt(x, lo, hi, pct=False):
    if not np.isfinite(x): return "-"
    return f"{x:.0%} ({lo:.0%} to {hi:.0%})" if pct else f"{x:.2f} ({lo:.2f} to {hi:.2f})"


def spot(D, col, B):
    v = D[col].to_numpy(float); bad = D.bad.to_numpy(); ok = np.isfinite(v)
    if ok.mean() < 0.9: return "-"
    v = np.where(ok, v, np.nanmedian(v))
    bs = [auroc(v[b], bad[b]) for b in B]
    return fmt(auroc(v, bad), *np.nanquantile(bs, [.025, .975]))


def rank(D, col, groups):
    per = D.groupby("case").apply(lambda d: spearman_case(d[col].to_numpy(float), d.quality.to_numpy()), include_groups=False)
    g = D.groupby("case").group.first().reindex(per.index); per = per.groupby(g).mean().dropna()
    if len(per) < 3: return f"{per.mean():.2f} (volumes: {', '.join(f'{x:.2f}' for x in per)})" if len(per) else "-"
    rng = np.random.default_rng(0); bs = [per.to_numpy()[rng.integers(0, len(per), len(per))].mean() for _ in range(1000)]
    return fmt(per.mean(), *np.quantile(bs, [.025, .975]))


def top1(D, col):
    """lamella: does the corrected mask score highest of the 4 given? per image, and each sequence once"""
    hits = []
    for c, d in D.groupby("case"):
        v = d[col].to_numpy(float)
        if not np.isfinite(v).all(): return "-"
        top = v == v.max(); hits.append((d.group.iloc[0], top[d.source.to_numpy() == "proofread"].sum() / top.sum()))
    h = pd.DataFrame(hits, columns=["g", "hit"]); per = h.groupby("g").hit.mean().to_numpy()
    rng = np.random.default_rng(0); bs = [per[rng.integers(0, len(per), len(per))].mean() for _ in range(1000)]
    return f"{h.hit.mean():.0%} / {fmt(per.mean(), *np.quantile(bs, [.025, .975]), pct=True)}"


def main(prefixes):
    Q = truth_table(); X = load_checks()
    if FINAL:   # labelled volumes: replace the vote by the real label (read here only, once per shortlisted check)
        Q = Q[Q.part == "labelled"].copy(); Q["quality"] = [real_dice(r.case, r.mask_id, r.dataset) for r in Q.itertuples()]
        cols_short = os.environ.get("SHORTLIST", "").split()
        X = X[[c for c in X.columns if c in cols_short]]
    sp = json.load(open(f"{REPO}/shared/splits/lamella_split.json")); CL = {i: c["cluster_id"] for c in sp["clusters"] for i in c["ids"]}
    Q["group"] = [CL.get(c, c) for c in Q.case]
    Q = Q[Q.part.isin(["labelled"] if FINAL else ["loop", "sealed"])]
    cols = [c for c in X.columns if not prefixes or any(c.startswith(p) for p in prefixes)]
    D0 = Q.merge(X[cols], left_on="mask_id", right_index=True, how="left")
    # a plain average of the overnight one-mask checks (ranks within the setting), the 'flat' bar
    out = ["# Day-run checks against true quality", "",
           "_Written by `evaluate.py`. Spot = AUROC for the worst quarter (higher better, 0.5 luck); rank = Spearman inside a case; 95% intervals, each sequence or volume once._", ""]
    settings = [("Lamella, corrected mask first among the 4 given (per image / per sequence; bar energy_l1 61% / 50%)", "lamella", "top1", lambda d: d[d.source != "track1"]),
                ("Lamella, spot the worst quarter of the 3 given models (bars: agreement 0.93, loose pieces 0.84, image-only 0.73)", "lamella", "spot", lambda d: d[d.source.str.startswith("model_")]),
                ("Lamella, our 8 models + 3 given (pool of 11), spot", "lamella", "spot", lambda d: d[d.source != "proofread"]),
                ("Vesicles, given candidates (truth = vote; in report_final.md the real label), spot", "vesicle", "spot", lambda d: d[d.source == "given"]),
                ("Vesicles, given candidates, rank inside a volume", "vesicle", "rank", lambda d: d[d.source == "given"]),
                ("Placenta, given candidates (truth = vote; in report_final.md the real label), spot", "placenta", "spot", lambda d: d[d.source == "given"]),
                ("Placenta, given candidates, rank inside a volume", "placenta", "rank", lambda d: d[d.source == "given"]),
                ("Vesicles, our 11 models, spot", "vesicle", "spot", lambda d: d[d.source == "track1"]),
                ("Placenta, our 11 models, spot", "placenta", "spot", lambda d: d[d.source == "track1"]),
                ("SynapseNet, our models (real labels), spot", "synapse", "spot", lambda d: d[d.source == "track1"])]
    for title, ds, job, sel in settings:
        D = sel(D0[D0.dataset == ds]).copy()
        if D.empty: continue
        have = [c for c in cols if D[c].notna().mean() > 0.9]
        if not have: continue
        flat_in = [c for c in ONE_SIDED if c in have]
        if flat_in: D["one_mask_average"] = D[flat_in].rank(pct=True).mean(1); have.append("one_mask_average")
        D["bad"] = D.quality < D.quality.quantile(.25)
        n = f"{D.case.nunique()} cases, {D.group.nunique()} groups, {len(D)} masks"
        out += [f"## {title}", "", f"_{n}_", "", "| check | value |", "|---|---|"]
        B = boot_groups(D.group.to_numpy()) if job == "spot" else None
        res = []
        for c in have:
            r = top1(D, c) if job == "top1" else spot(D, c, B) if job == "spot" else rank(D, c, D.group)
            res.append((c, r))
        key = lambda t: -float(t[1].split(" ")[0].rstrip("%")) if t[1] not in ("-",) else 9
        for c, r in sorted(res, key=key): out.append(f"| {c} | {r} |")
        out.append("")
    txt = "\n".join(out); open(os.path.join(HERE, "report_final.md" if FINAL else "report.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    main(sys.argv[1:])


def loo_quality():
    """given 3D masks: Dice with the vote of the OTHER given masks (audit, 16 Dec: the full vote includes the mask and flatters it by ~0.03 against masks
    that are not in the vote, such as our own models'). From e22/loo_line.py."""
    return {k: v["loo"] for k, v in json.load(open(f"{DW}/e22fix/loo.json")).items()}


def fair_line(ds):
    """the bad line for 3D: 25% quantile of the given masks' leave-one-out Dice (loop + sealed volumes)"""
    Q = truth_table(); L = loo_quality()
    ids = Q[(Q.dataset == ds) & (Q.source == "given") & Q.part.isin(["loop", "sealed"])].mask_id
    return float(np.quantile([L[k] for k in ids if k in L], .25))
