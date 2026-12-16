# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "tifffile", "imagecodecs"]
# ///
"""E24 (Will's P3): Fred's "lamella in one piece, then energy_l1" (67.4% against 60.6%, fair test, docs/notes/2026-12-15-fred-smallest-set-and-standalone.md)
over 20 image-fit seeds and 20 random sequence fold splits, each milling sequence counted once, with intervals.
- energy_l1 recomputed from the sweep cache (data/_work/sweep_lamella, half size) with its sampling seed set (seed 0..19); the original code shares one
  generator across calls, which is the seed spread the audit found (57.6 to 61.4%).
- one piece: Fred's measure (workspaces/fred/standalone/shape_rules.py, imported idea, not his file): share of the lamella (class 2) outside its biggest piece,
  on the full-size given masks. A mask breaks the rule if above the limit; if all four break it none is thrown out.
- (a) the fixed limit 0.001 (Fred's reported setting); (b) the fair test: limit chosen from {0, 0.001, 0.01, 0.05, off} on 4 folds of sequences, scored on the 5th, over 20 splits.
usage (repo root): uv run workspaces/will/dayrun/e24/one_piece.py [WORKERS]  -> e24/report_e24.md (cache data/_work/dayrun/e24/)
"""
import csv, json, os, sys
import numpy as np, pandas as pd, tifffile
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/will/sweep-lamella"))
import signals as S  # noqa: E402
OUT = os.path.join(REPO, "data/_work/dayrun/e24"); SEEDS = range(20); LIMITS = [0, 0.001, 0.01, 0.05, np.inf]
SP = json.load(open(os.path.join(REPO, "shared/splits/lamella_split.json"))); DEV = sorted(SP["dev"])
SEQ = {i: c["cluster_id"] for c in SP["clusters"] for i in c["ids"]}
D = "data/fibsem/"


def one(i):
    f = f"{OUT}/{i}.json"
    if os.path.exists(f): return json.load(open(f))
    rows = {r["image_id"]: r for r in csv.DictReader(open(REPO + "/" + D + "data.csv"))}[i]
    key = {r["image_id"]: r for r in csv.DictReader(open(REPO + "/" + D + "key.csv"))}[i]
    order = np.array(list("ABCD"))[np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)]   # the sweep cache's slot order
    piece, roles = [], []
    for s in order:
        m = tifffile.imread(f"{REPO}/{D}{rows['label_' + s]}"); lam = m == 2
        sz = np.bincount(ndi.label(lam)[0].ravel())[1:]; piece.append(float(1 - sz.max() / sz.sum()) if len(sz) else 1.0); roles.append(key[s])
    z = np.load(f"{REPO}/data/_work/sweep_lamella/{i}.npz"); d = {"X": z["X"], "L": z["L"]}; F = d["X"][:, 16:19]; L = d["L"]
    en = []
    for s in SEEDS:
        m = S._gauss_fit(F, L, ~S._dis(L), rng=np.random.default_rng(s)); lp = S._gauss_lp(m, F)
        en.append([float(lp[np.arange(len(L)), L[:, a]].sum() - S._boundary(L[:, a].reshape(S.H, S.W)).sum()) for a in range(4)])
    r = dict(image=i, piece=piece, proof=roles.index("proofread"), energy=en); os.makedirs(OUT, exist_ok=True); json.dump(r, open(f, "w")); return r


def hit(e, piece, proof, lim):
    e = np.array(e, float); br = np.array(piece) > lim
    if br.all(): br[:] = False
    e[br] = -np.inf; t = e == e.max(); return t[proof] / t.sum()


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 8) as p: R = p.map(one, DEV)
    seq = np.array([SEQ[r["image"]] for r in R]); us = np.unique(seq)
    H = np.array([[[hit(r["energy"][s], r["piece"], r["proof"], l) for r in R] for l in LIMITS] for s in SEEDS])   # seed x limit x image
    per_seq = lambda h: pd.Series(h).groupby(seq).mean().mean()
    base = H[:, -1]; fixed = H[:, 1]
    rng = np.random.default_rng(0); B = [rng.choice(us, len(us)) for _ in range(2000)]
    def boot_diff(a, b):   # a, b: image arrays; per-sequence mean difference, redrawn sequences
        g = pd.Series(a - b).groupby(seq).mean(); return [g.loc[x].mean() for x in B]
    # fair test: 20 random fold splits of sequences (5 folds), limit chosen on 4 folds by per-sequence hit rate (ties -> the earlier = stricter)
    fair = []; chosen = []
    for k in range(20):
        fold = dict(zip(us, np.random.default_rng(100 + k).permutation(len(us)) % 5)); fi = np.array([fold[c] for c in seq]); s = k % 20
        h = np.zeros(len(R))
        for f in range(5):
            tr = fi != f; sc = [pd.Series(H[s, li][tr]).groupby(seq[tr]).mean().mean() for li in range(len(LIMITS))]
            li = int(np.argmax(np.round(sc, 9))); chosen.append(LIMITS[li]); h[~tr] = H[s, li][~tr]
        fair.append(h)
    fair = np.array(fair)
    out = ["# E24: Fred's 'lamella in one piece, then energy_l1', over 20 seeds and 20 fold splits (132 dev images, 42 sequences; luck 25%)", "",
           "| method | per image: mean over seeds (min to max) | per sequence: mean (min to max) |", "|---|---|---|"]
    for n, h in (("energy_l1 alone", base), ("one piece (limit 0.001) then energy_l1", fixed), ("one piece, limit chosen in folds (fair test)", fair)):
        pi = h.mean(1); ps = np.array([per_seq(x) for x in h])
        out.append(f"| {n} | {pi.mean():.1%} ({pi.min():.1%} to {pi.max():.1%}) | {ps.mean():.1%} ({ps.min():.1%} to {ps.max():.1%}) |")
    dfx = [np.mean(boot_diff(fixed[s], base[s])) for s in SEEDS]
    allb = np.array([boot_diff(fixed[s], base[s]) for s in SEEDS]).mean(0)
    allf = np.array([boot_diff(fair[k], base[k % 20]) for k in range(20)]).mean(0)
    imgs_fixed = [(fixed[s] > base[s]).sum() for s in SEEDS]; imgs_broken = [(fixed[s] < base[s]).sum() for s in SEEDS]
    sb = [pd.Series(fixed[s] - base[s]).groupby(seq).mean() for s in SEEDS]
    out += ["", f"- Gain of the fixed rule per sequence, averaged over seeds: {np.mean(allb):+.1%} (95% over redrawn sequences {np.quantile(allb, .025):+.1%} to {np.quantile(allb, .975):+.1%}); "
            f"per seed from {min(dfx):+.1%} to {max(dfx):+.1%}.",
            f"- Images fixed / broken by the fixed rule, per seed: {min(imgs_fixed)} to {max(imgs_fixed)} fixed, {min(imgs_broken)} to {max(imgs_broken)} broken; "
            f"sequences better / worse: {min((x > 0).sum() for x in sb)} to {max((x > 0).sum() for x in sb)} / {min((x < 0).sum() for x in sb)} to {max((x < 0).sum() for x in sb)}.",
            f"- Fair test gain per sequence: {np.mean(allf):+.1%} ({np.quantile(allf, .025):+.1%} to {np.quantile(allf, .975):+.1%}); limits chosen: "
            + ", ".join(f"{l}: {chosen.count(l)}" for l in LIMITS),
            f"- Proofread masks that break the 0.001 rule: {np.mean([r['piece'][r['proof']] > 0.001 for r in R]):.0%}; given model masks: "
            f"{np.mean([p > 0.001 for r in R for k, p in enumerate(r['piece']) if k != r['proof']]):.0%}.",
            "- Which sequences gain (fixed rule, mean over seeds): " + ", ".join(f"{c} {v:+.0%}" for c, v in pd.concat(sb, axis=1).mean(1).sort_values().items() if abs(v) > 1e-9)]
    txt = "\n".join(out); open(os.path.join(HERE, "report_e24.md"), "w").write(txt); print(txt)
