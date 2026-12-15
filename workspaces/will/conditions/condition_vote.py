# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "joblib"]
# ///
"""A vote that trusts each lamella model by image condition, against a plain vote and the best single model.

Only the three model masks vote; the proofread mask is used only to learn the table (training folds) and to score
(test fold). Conditions are label-free: 'material' = the models' plurality label (ties -> model_1), then per image
inside that material: brightness quintile (sigma 4 blur), contrast quintile (local std, sigma 4), and distance to the
plurality label's border (0-2, 2-5, 5-15, >15 px).

For each pixel the 'pattern' is the triple of model labels (125 kinds). Rules:
  model_1        the best single model
  vote           plurality, ties -> model_1
  pattern        learned: for each pattern, the label most often right in training folds (no conditions)
  +bright, +border, +contrast, all   learned per (condition cell, pattern); falls back to 'pattern' when the cell has
                 fewer than MIN training pixels for that pattern
Folds: the 5 grouped dev folds (milling sequences never split). Holdout never loaded.
Scored per image on all pixels and on disputed pixels (models not unanimous); averaged per milling sequence; 95%
intervals for differences re-draw sequences.

Usage: uv run condition_vote.py [-j 32]  -> data/_work/conditions/condition_vote_counts.npz, results_condition_vote.md
"""
import csv, json, sys
from pathlib import Path
import numpy as np, tifffile
from scipy import ndimage as ndi
from joblib import Parallel, delayed

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
LAM = ROOT / "data/fibsem"
OUT = ROOT / "data/_work/conditions"; OUT.mkdir(parents=True, exist_ok=True)
S = json.load(open(ROOT / "shared/splits/lamella_split.json")); DEV = sorted(S["dev"])
SEQ = {i: c["cluster_id"] for c in S["clusters"] for i in c["ids"]}
FOLD = {i: int(f.split("_")[1]) for f, ids in S["dev_folds"].items() for i in ids}
ROWS = {r["image_id"]: r for r in csv.DictReader(open(LAM / "data.csv"))}
KEY = {r["image_id"]: r for r in csv.DictReader(open(LAM / "key.csv"))}
MODELS = ("model_1", "model_2", "model_3")
NQ, NB = 5, 4                    # quintiles; border-distance bins
MIN = 200


def quint(v, sel_by):
    """Per-material quintile of v inside this image (material = plurality label)."""
    q = np.zeros(v.shape, np.int64)
    for c in range(5):
        s = sel_by == c
        if s.sum() < 50: continue
        e = np.quantile(v[s], np.linspace(0, 1, NQ + 1))[1:-1]
        q[s] = np.searchsorted(e, v[s], side="right")
    return q


def one(i):
    slot = {v: s for s, v in KEY[i].items() if s in "ABCD"}
    a = tifffile.imread(LAM / ROWS[i]["image"]).astype(np.float32); a = a[..., 0] if a.ndim == 3 else a
    lo, hi = np.percentile(a, [1, 99]); img = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
    M = [tifffile.imread(LAM / ROWS[i][f"label_{slot[m]}"]).astype(np.int64) for m in MODELS]
    P = tifffile.imread(LAM / ROWS[i][f"label_{slot['proofread']}"]).astype(np.int64)
    # plurality, ties -> model_1
    plur = np.where((M[1] == M[2]) & (M[0] != M[1]), M[1], M[0])
    mu = ndi.gaussian_filter(img, 4); sd = np.sqrt(np.maximum(ndi.gaussian_filter(img ** 2, 4) - mu ** 2, 0))
    bq, cq = quint(mu, plur), quint(sd, plur)
    b = np.zeros(plur.shape, bool)
    b[:-1] |= plur[:-1] != plur[1:]; b[1:] |= plur[:-1] != plur[1:]
    b[:, :-1] |= plur[:, :-1] != plur[:, 1:]; b[:, 1:] |= plur[:, :-1] != plur[:, 1:]
    d = ndi.distance_transform_edt(~b)
    db = np.digitize(d, [2, 5, 15])
    pat = M[0] * 25 + M[1] * 5 + M[2]
    # one count table per condition set: [cell, pattern, true]
    out = {}
    for name, cell, ncell in (("pattern", np.zeros_like(pat), 1),
                              ("+bright", plur * NQ + bq, 5 * NQ),
                              ("+border", plur * NB + db, 5 * NB),
                              ("+contrast", plur * NQ + cq, 5 * NQ),
                              ("all", ((plur * NQ + bq) * NQ + cq) * NB + db, 5 * NQ * NQ * NB)):
        idx = (cell * 125 + pat) * 5 + P
        out[name] = np.bincount(idx.ravel(), minlength=ncell * 125 * 5).reshape(ncell, 125, 5).astype(np.int32)
    return i, out


def main():
    j = int(sys.argv[sys.argv.index("-j") + 1]) if "-j" in sys.argv else 16
    res = dict(Parallel(n_jobs=j, verbose=2)(delayed(one)(i) for i in DEV))
    names = list(next(iter(res.values())).keys())
    np.savez_compressed(OUT / "condition_vote_counts.npz", ids=np.array(DEV),
                        **{f"{n}__{i}": res[i][n] for i in DEV for n in names})

    pats = np.arange(125); p1, p2, p3 = pats // 25, (pats // 5) % 5, pats % 5
    vote = np.where((p2 == p3) & (p1 != p2), p2, p1)
    disputed = ~((p1 == p2) & (p2 == p3))

    def score(counts, choice):
        """counts [cell,125,5], choice [cell,125] -> (errors all, n all, errors disputed, n disputed)"""
        right = np.take_along_axis(counts, choice[..., None], 2)[..., 0]
        tot = counts.sum(2)
        return (tot - right).sum(), tot.sum(), (tot - right)[:, disputed].sum(), tot[:, disputed].sum()

    rows = {}   # rule -> image -> (eall, nall, edis, ndis)
    for f in range(5):
        test = [i for i in DEV if FOLD[i] == f]; train = [i for i in DEV if FOLD[i] != f]
        base = sum(res[i]["pattern"] for i in train)[0]                    # [125,5]
        base_choice = np.where(base.sum(1) > 0, base.argmax(1), vote)
        for i in test:
            c0 = res[i]["pattern"]
            rows.setdefault("model_1", {})[i] = score(c0, p1[None].repeat(1, 0))
            rows.setdefault("vote", {})[i] = score(c0, vote[None])
            rows.setdefault("pattern", {})[i] = score(c0, base_choice[None])
        for name in names[1:]:
            T = sum(res[i][name] for i in train)                           # [cell,125,5]
            ch = np.where(T.sum(2) >= MIN, T.argmax(2), base_choice[None])
            for i in test:
                rows.setdefault(name, {})[i] = score(res[i][name], ch)

    # per-sequence means and sequence bootstrap of differences
    seqs = sorted({SEQ[i] for i in DEV}); rng = np.random.default_rng(0)
    def per_seq(rule, k):
        v = []
        for s in seqs:
            ids = [i for i in DEV if SEQ[i] == s]
            e = sum(rows[rule][i][k] for i in ids); n = sum(rows[rule][i][k + 1] for i in ids)
            v.append(e / n if n else np.nan)
        return np.array(v)
    L = ["# Condition-aware vote on lamella (5-fold CV by milling sequence, 132 dev images)", "",
         "Generated by `condition_vote.py`. Only the three model masks vote; proofread is used to learn (training folds) and",
         "score (test fold). Error = share of pixels whose label differs from proofread, averaged per milling sequence",
         f"({len(seqs)} sequences). Disputed = pixels where the three models are not unanimous. Brackets: 95% interval of",
         "the difference, re-drawing sequences.", "",
         "| Rule | Error, all pixels | vs vote (all) | Error, disputed pixels | vs vote (disputed) | vs pattern (disputed) |", "|---|---|---|---|---|---|"]
    ref_v = per_seq("vote", 2); ref_p = per_seq("pattern", 2); ref_va = per_seq("vote", 0)
    for rule in ["model_1", "vote", "pattern"] + names[1:]:
        a, d = per_seq(rule, 0), per_seq(rule, 2)
        def diff(ref, d=d):
            x = d - ref; ok = ~np.isnan(x); x = x[ok]
            bs = [rng.choice(x, len(x)).mean() for _ in range(2000)]
            lo, hi = np.percentile(bs, [2.5, 97.5])
            fmt = "{:+.3f}" if abs(x.mean()) < 0.01 else "{:+.1f}"
            return f"{fmt.format(100 * x.mean())} [{fmt.format(100 * lo)}, {fmt.format(100 * hi)}]"
        L.append(f"| {rule} | {100 * np.nanmean(a):.3f}% | {diff(ref_va, a)} | {100 * np.nanmean(d):.1f}% | {diff(ref_v)} | {diff(ref_p)} |")
    # what the table learned: where it overrules the vote, most-used cells (all folds pooled, for reading only)
    T = sum(res[i]["+bright"] for i in DEV)
    ch = T.argmax(2); v = vote[None].repeat(T.shape[0], 0)
    over = [(T[c, p].sum(), c, p) for c in range(T.shape[0]) for p in range(125) if ch[c, p] != v[c, p] and T[c, p].sum() >= MIN]
    over.sort(reverse=True)
    NAMES = ["bg", "Pt", "lam", "crack", "vac"]
    L += ["", "## Where the +bright table overrules the vote (all dev pooled, for reading only)", "",
          "| Material (plurality) | Brightness quintile | model_1, model_2, model_3 say | Vote | Table picks | Pixels | Table right |",
          "|---|---|---|---|---|---|---|"]
    for n, c, p in over[:15]:
        L.append(f"| {NAMES[c // NQ]} | {c % NQ + 1} (1 dark) | {NAMES[p // 25]}, {NAMES[(p // 5) % 5]}, {NAMES[p % 5]} | "
                 f"{NAMES[vote[p]]} | {NAMES[ch[c, p]]} | {n} | {100 * T[c, p, ch[c, p]] / n:.0f}% (vote {100 * T[c, p, vote[p]] / n:.0f}%) |")
    (Path(__file__).parent / "results_condition_vote.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
