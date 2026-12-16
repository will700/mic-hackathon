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
        line += f"   against shipped {100 * d.mean():+5.1f} points ({100 * np.percentile(b, 2.5):+.1f} to {100 * np.percentile(b, 97.5):+.1f})"
    print(line)


for mode in MODES:
    import glob
    df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"{W}/judge100/pick_{mode}.csv") + glob.glob(f"{W}/judge100/pick_{mode}_s*.csv"))]); g = df.groupby("image_id")[ROLES].mean(); meta = df.drop_duplicates("image_id").set_index("image_id")
    ids = list(g.index); seq = meta.loc[ids, "sequence"].values; bits = meta.loc[ids, "bits"].values
    ship, learn, mix, learn_piece = [], [], [], []
    for i in ids:
        e, br = shipped(i); l = g.loc[i].values
        ship.append(int(np.argmax(e - 1e12 * br)) == 3); learn.append(int(np.argmax(l)) == 3); learn_piece.append(int(np.argmax(l - 1e12 * br)) == 3)
        mix.append(int(np.argmax(z(e) + z(l) - 1e12 * br)) == 3)
    ship, learn, mix, learn_piece = map(np.array, (ship, learn, mix, learn_piece))
    print(f"\n== input: {mode} ({df.seed.nunique()} seeds averaged, {len(ids)} images, {len(set(seq))} sequences)")
    summary("shipped (one piece, image fit)", ship, seq); summary("learned", learn, seq, ship); summary("learned after one-piece rule", learn_piece, seq, ship)
    summary("mix: shipped + learned (untuned)", mix, seq, ship)
    for b in (8, 16):
        k = bits == b; print(f"   {b}-bit ({k.sum()} images): shipped {100 * ship[k].mean():.0f}%, learned {100 * learn[k].mean():.0f}%, mix {100 * mix[k].mean():.0f}%")
    per_seed = [np.mean([np.argmax(r[ROLES].values) == 3 for _, r in d.iterrows()]) for _, d in df.groupby("seed")]
    print("   learned, each seed alone, per image:", ", ".join(f"{100 * v:.1f}%" for v in per_seed), "| both right:", int((ship & learn).sum()), "only shipped:", int((ship & ~learn).sum()),
          "only learned:", int((~ship & learn).sum()), "neither:", int((~ship & ~learn).sum()))
