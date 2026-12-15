# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs"]
# ///
"""What goes in each pillar if the job is "spot a bad mask", not "find the human-corrected one"?

Lamella dev images only. Reuses Will's saved scores (sweep-lamella/scores.json) and judges the 3 MODEL masks; the
human-corrected label is used only as the truth. Agreement is recomputed among the 3 models, because a real user has
no corrected mask in the pool. Errors are pooled across images (the accept/reject question). Combinations are chosen on
4 grouped folds and scored on the fifth. Run from the repo root: uv run workspaces/yoel/pillar-combos/combos.py"""
import csv, itertools, json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, tifffile
from scipy.stats import rankdata, spearmanr
R = Path(__file__).resolve().parents[3]; D = R / "data/fibsem"
rows = {r["image_id"]: r for r in csv.DictReader(open(D / "data.csv"))}
key = {r["image_id"]: r for r in csv.DictReader(open(D / "key.csv"))}
split = json.load(open(R / "shared/splits/lamella_split.json")); DEV = sorted(split["dev"])
FOLD = {i: int(f.split("_")[1]) for f, v in split["dev_folds"].items() for i in v}
CLU = {i: c["cluster_id"] for c in split["clusters"] for i in c["ids"]}
S = json.load(open(R / "workspaces/will/sweep-lamella/scores.json"))
MODELS = ["model_1", "model_2", "model_3"]
PHYS = ["neg_specks", "neg_components", "neg_lamella_pieces", "neg_perimeter", "neg_vacuum_area", "boundary_smooth", "layout_loglik", "layout_rare"]
IMG1 = ["even_grey", "otsu_like", "edge_on_boundary"]                  # image fit, works on one mask
IMGN = ["fit_intensity3", "fit_band10", "fit_multiscale_gauss", "energy_l5"]   # image fit, needs the other masks (pool had the proofread)

def load(i):
    L = {key[i][s]: tifffile.imread(D / rows[i]["label_" + s]) for s in "ABCD"}
    M = [L[m] for m in MODELS]; P = L["proofread"]
    acc = [float((m == P).mean()) for m in M]
    ag = [float(np.mean([(M[a] == M[b]).mean() for b in range(3) if b != a])) for a in range(3)]
    return acc, ag

def miou(i):
    L = {key[i][c]: tifffile.imread(D / rows[i]["label_" + c]) for c in "ABCD"}; P = L["proofread"]; out = []
    for m in MODELS:
        v = {k: ((L[m] == k) & (P == k)).sum() / ((L[m] == k) | (P == k)).sum() for k in range(5) if ((L[m] == k) | (P == k)).any()}
        out.append([float(np.mean(list(v.values()))), float(v.get(2, 1))])
    return out

def auroc(score, bad):
    r = rankdata(-score); n = bad.sum(); return (r[bad].sum() - n * (n + 1) / 2) / (n * (len(bad) - n))

if __name__ == "__main__":
    with ProcessPoolExecutor() as ex: Z = list(ex.map(load, DEV))
    acc = np.array([z[0] for z in Z]); X = {"agree_3models": np.array([z[1] for z in Z])}
    for n in PHYS + IMG1 + IMGN:
        out = []
        for i in DEV:
            roles = np.array([key[i][s] for s in "ABCD"])[np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)]  # Will's shuffle
            out.append([S[n][i][int(np.flatnonzero(roles == m)[0])] for m in MODELS])
        X[n] = np.array(out, float)
    X["KNOWING THE MODEL (control)"] = np.tile(acc.mean(0), (len(DEV), 1))
    fold = np.repeat([FOLD[i] for i in DEV], 3); clu = np.repeat([CLU[i] for i in DEV], 3)
    y = acc.ravel(); bad = y < np.quantile(y, .25)
    cl = np.unique(clu); rng = np.random.default_rng(0); boots = [np.concatenate([np.flatnonzero(clu == c) for c in rng.choice(cl, len(cl))]) for _ in range(500)]
    def line(n, s):
        ci = np.percentile([auroc(s[b], bad[b]) for b in boots if 0 < bad[b].sum() < len(b)], [2.5, 97.5])
        per = np.mean([auroc(s[k::3], y[k::3] < np.quantile(y[k::3], .25)) for k in range(3)])
        print(f"{n:34s} AUROC {auroc(s, bad):.2f} [{ci[0]:.2f} {ci[1]:.2f}]  within one model {per:.2f}  rho {spearmanr(s, y).statistic:+.2f}")
    print(len(DEV), "images,", len(cl), "clusters; bad = worst quarter, accuracy <", round(float(np.quantile(y, .25)), 4))
    for n in sorted(X, key=lambda n: -auroc(X[n].ravel(), bad)): line(n, X[n].ravel())
    base = [n for n in X if "control" not in n]
    print("\ntechniques that measure the same thing (|rho| >= 0.7 pooled):")
    for a, b in itertools.combinations(base, 2):
        r = spearmanr(X[a].ravel(), X[b].ravel()).statistic
        if abs(r) >= .7: print(f"  {a} ~ {b}: {r:+.2f}")
    Q = {}
    def q(n, tr):                                    # percentile of each value among the training masks
        k = (n, tr)
        if k not in Q:
            t = np.sort(X[n].ravel()[fold != tr]); v = X[n].ravel()
            Q[k] = (np.searchsorted(t, v, "left") + np.searchsorted(t, v, "right")) / 2 / len(t)
        return Q[k]
    def nested(pool, kmax=3):
        out = np.zeros(len(y)); picks = []
        for f in range(5):
            tr = fold != f
            best = max((c for k in range(1, kmax + 1) for c in itertools.combinations(pool, k)), key=lambda c: auroc(sum(q(n, f) for n in c)[tr], bad[tr]))
            out[~tr] = (sum(q(n, f) for n in best) / len(best))[~tr]; picks.append("+".join(best))
        return out, picks
    print("\nbest set of up to 3, chosen on 4 folds, scored on the fifth:")
    for name, pool in {"physics only (one mask)": PHYS, "image fit only (one mask)": IMG1, "physics + image fit (one mask)": PHYS + IMG1,
                       "agreement only": ["agree_3models"], "agreement + physics": ["agree_3models"] + PHYS, "agreement + image fit (one mask)": ["agree_3models"] + IMG1,
                       "all three pillars": ["agree_3models"] + PHYS + IMG1}.items():
        s, p = nested(pool); line(name, s); print("     picks:", " | ".join(p))

    # --- does it survive another definition of "bad", and what does a reviewer gain? ---
    def rankavg(*ns): return sum(rankdata(X[n].ravel()) for n in ns) / len(ns)
    with ProcessPoolExecutor() as ex: J = np.array(list(ex.map(miou, DEV)))
    rules = {"agreement": rankavg("agree_3models"), "agreement + pieces": rankavg("agree_3models", "neg_components"),
             "pieces + smooth border (one mask)": rankavg("neg_components", "boundary_smooth"), "pieces (one mask)": rankavg("neg_components"),
             "image fit, best for the corrected mask": rankavg("fit_intensity3"), "random": np.random.default_rng(1).random(len(y))}
    defs = {"acc worst 25%": bad, "acc worst 10%": y < np.quantile(y, .1), "mIoU worst 25%": J[:, :, 0].ravel() < np.quantile(J[:, :, 0], .25),
            "lamella IoU worst 25%": J[:, :, 1].ravel() < np.quantile(J[:, :, 1], .25)}
    print("\nfixed rules, AUROC under four definitions of bad, then share of all wrong pixels in the masks sent to review first (5/10/20%)")
    err = 1 - y
    for n, s in rules.items():
        o = np.argsort(s); share = [err[o[:round(len(y) * b)]].sum() / err.sum() for b in (.05, .1, .2)]
        print(f"{n:40s} " + "  ".join(f"{k} {auroc(s, b):.2f}" for k, b in defs.items()) + "   caught " + " / ".join(f"{x:.0%}" for x in share))
    o = np.argsort(y); print("perfect order caught", " / ".join(f"{err[o[:round(len(y) * b)]].sum() / err.sum():.0%}" for b in (.05, .1, .2)))

    # --- 3D spot check, reading Will's saved tables: does a score mean the same across volumes? Reported, not searched ---
    for title, f, truth, cols in (("vesicles, 5 volumes x 8", "sweep-vesicles/results/gt_rows.csv", "dice_true", ["agree_median_dice", "agree_soft_dice_vote", "shape_thickness_cv", "shape_thickness_dev", "shape_speck_frac", "img_sheet_dice", "z_slice_dice"]),
                                  ("placenta, 2 volumes x 10", "sweep-placenta/out/gt_check_rows.csv", "true_dice", ["dice_loo_vote3", "median_dice", "clf_maj_softdice", "fisher_tex", "surf_vol", "log_comps", "flicker"])):
        T = [r for r in csv.DictReader(open(R / "workspaces/will" / f)) if r.get("kind", "real") == "real"]
        t = np.array([float(r[truth]) for r in T]); case = np.array([r["case"] for r in T])
        print(f"\n{title}, {len(T)} masks: rho pooled across volumes | mean within volume")
        for c in cols:
            v = np.array([float(r[c]) for r in T])
            print(f"  {c:22s} {spearmanr(v, t).statistic:+.2f} | {np.mean([spearmanr(v[case == k], t[case == k]).statistic for k in np.unique(case)]):+.2f}")
