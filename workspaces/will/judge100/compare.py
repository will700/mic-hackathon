# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas"]
# ///
"""Learned picker (learned_pick.py) against the shipped lamella order (one-piece rule, then image fit; day run E24 cache, image-fit seed 0), on the same
132 dev images: corrected mask first per image and per milling sequence, with a paired interval over sequences, and one untuned mix (the two orders'
within-image z-scores added, one-piece rule kept).
usage (repo root): uv run workspaces/will/judge100/compare.py [MODES...]   -> printed table"""
import ast, json, os, sys
import numpy as np, pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")); W = os.path.join(ROOT, "data/_work")
ROLES = ["model_1", "model_2", "model_3", "proofread"]   # the E24 cache's order (sorted names)
MODES = sys.argv[1:] or ["mask", "img", "set"]


import csv
KEY = {r["image_id"]: [r[s] for s in "ABCD"] for r in csv.DictReader(open(os.path.join(ROOT, "data/fibsem/key.csv")))}


V6 = pd.read_csv(os.path.join(W, "judge100/v6_lamella.csv")).set_index("image_id")


def z(v): v = np.asarray(v, float); return (v - v.mean()) / (v.std() + 1e-9)


def shipped(i):
    d = json.load(open(f"{W}/dayrun/e24/{i}.json")); e = d["energy"]; e = np.array(ast.literal_eval(e) if isinstance(e, str) else e)[0]
    br = np.array(d["piece"]) > 0.001; br = br & ~br.all()
    slots = np.array(list("ABCD"))[np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)]   # the cache's own shuffled slot order (e24/one_piece.py)
    roles = [KEY[i]["ABCD".index(x)] for x in slots]; o = [roles.index(r) for r in ROLES]; assert o[3] == d["proof"], i   # put it in ROLES order
    return e[o], br[o]


def summary(name, ok, seq, base=None):
    s = pd.DataFrame(dict(ok=ok, seq=seq)).groupby("seq").ok.mean(); rng = np.random.default_rng(0); idx = rng.integers(0, len(s), (5000, len(s)))
    line = f"{name:34s} {100 * np.mean(ok):5.1f}% per image   {100 * s.mean():5.1f}% per sequence ({100 * np.percentile(s.values[idx].mean(1), 2.5):.0f} to {100 * np.percentile(s.values[idx].mean(1), 97.5):.0f})"
    if base is not None:
        d = (s - pd.DataFrame(dict(ok=base, seq=seq)).groupby("seq").ok.mean()).values; b = d[idx].mean(1)
        line += f"   against {100 * d.mean():+5.1f} points ({100 * np.percentile(b, 2.5):+.1f} to {100 * np.percentile(b, 97.5):+.1f})"
    print(line)


for mode in MODES:
    import glob
    df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"{W}/judge100/pick_{mode}.csv") + glob.glob(f"{W}/judge100/pick_{mode}_s*.csv"))]); g = df.groupby("image_id")[ROLES].mean(); meta = df.drop_duplicates("image_id").set_index("image_id")
    ids = list(g.index); seq = meta.loc[ids, "sequence"].values; bits = meta.loc[ids, "bits"].values
    ship, learn, mix, learn_piece, v6, mix6 = [], [], [], [], [], []
    for i in ids:
        e, br = shipped(i); l = g.loc[i].values; s6 = V6.loc[i, ROLES].values.astype(float)
        v6.append(int(np.argmax(s6)) == 3); mix6.append(int(np.argmax(z(s6) + z(l) - 1e12 * br)) == 3)
        ship.append(int(np.argmax(e - 1e12 * br)) == 3); learn.append(int(np.argmax(l)) == 3); learn_piece.append(int(np.argmax(l - 1e12 * br)) == 3)
        mix.append(int(np.argmax(z(e) + z(l) - 1e12 * br)) == 3)
    ship, learn, mix, learn_piece, v6, mix6 = map(np.array, (ship, learn, mix, learn_piece, v6, mix6))
    print(f"\n== input: {mode} ({df.seed.nunique()} seeds averaged, {len(ids)} images, {len(set(seq))} sequences)")
    print("(the last column is against judge v6)")
    summary("v5 (one piece, image fit)", ship, seq); summary("judge v6", v6, seq); summary("learned", learn, seq, v6); summary("learned after one-piece rule", learn_piece, seq, v6)
    summary("mix: v5 + learned (untuned)", mix, seq, v6); summary("mix: v6 + learned (untuned)", mix6, seq, v6)
    for b in (8, 16):
        k = bits == b; print(f"   {b}-bit ({k.sum()} images): v5 {100 * ship[k].mean():.0f}%, v6 {100 * v6[k].mean():.0f}%, learned {100 * learn[k].mean():.0f}%, mix {100 * mix[k].mean():.0f}%")
    per_seed = [np.mean([np.argmax(r[ROLES].values) == 3 for _, r in d.iterrows()]) for _, d in df.groupby("seed")]
    print("   learned, each seed alone, per image:", ", ".join(f"{100 * v:.1f}%" for v in per_seed), "| both right:", int((v6 & learn).sum()), "only v6:", int((v6 & ~learn).sum()),
          "only learned:", int((~v6 & learn).sum()), "neither:", int((~v6 & ~learn).sum()))

# How many networks to average: corrected mask first for every k, over random sets of k seeds (no one-piece rule, then with it)
if "set" in MODES:
    import glob, itertools
    df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"{W}/judge100/pick_set.csv") + glob.glob(f"{W}/judge100/pick_set_s*.csv"))])
    seeds = sorted(df.seed.unique()); ids = sorted(df.image_id.unique()); A = np.stack([df[df.seed == s].set_index("image_id").loc[ids, ROLES].values for s in seeds])   # seed, image, role
    seq = df.drop_duplicates("image_id").set_index("image_id").loc[ids, "sequence"].values; BR = np.stack([shipped(i)[1] for i in ids]); rng = np.random.default_rng(1)
    print(f"\n== how many networks to average ({len(seeds)} seeds: {seeds})")
    for k in [k for k in (1, 2, 3, 4, 6, 8) if k <= len(seeds)]:
        sets = list(itertools.combinations(range(len(seeds)), k)); sets = [sets[j] for j in rng.permutation(len(sets))[:60]]
        a = [(np.argmax(A[list(c)].mean(0), 1) == 3) for c in sets]; b = [(np.argmax(A[list(c)].mean(0) - 1e12 * BR, 1) == 3) for c in sets]
        ps = lambda o: pd.Series(o.astype(float)).groupby(seq).mean().mean()
        print(f"   {k} network(s), {len(sets):2d} sets: per image {100 * np.mean(a):.1f}% ({100 * np.min([x.mean() for x in a]):.0f} to {100 * np.max([x.mean() for x in a]):.0f}), per sequence {100 * np.mean([ps(x) for x in a]):.1f}%"
              f" | after the one-piece rule: per image {100 * np.mean(b):.1f}% ({100 * np.min([x.mean() for x in b]):.0f} to {100 * np.max([x.mean() for x in b]):.0f}), per sequence {100 * np.mean([ps(x) for x in b]):.1f}%")
