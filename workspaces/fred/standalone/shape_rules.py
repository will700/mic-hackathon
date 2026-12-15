"""Fred's idea: throw out masks that break simple shape rules, THEN let energy_l1 (image fit) pick from what is left.

Run:  python shape_rules.py       (about two minutes; 132 dev images, full resolution masks)

Rules, each looking at one mask only. A mask with no cracks passes the crack rules.
  one piece         share of the lamella that lies outside its biggest piece (0 = truly one piece)
  one slab          the same, with lamella and cracks/holes counted together
  no vacuum inside  share of the slab that is vacuum fully enclosed by lamella and cracks
  cracks touch      share of crack pixels more than 5 px away from the lamella
  cracks thin       average crack width in pixels (4 x the average distance to the crack's edge)
  cracks connected  number of separate crack pieces
Each rule has a few strictness settings. A mask breaks the rule if its number is ABOVE the limit. If all four masks
break it, none is thrown out. The fair test chooses the limit on 4 groups of milling sequences and scores the 5th.
"""
import csv
import itertools
import json
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy import ndimage as ndi

from per_class import DEV, HERE, ROOT, SEQ, key, read, rows, split

# Second version, after the literature review: class 3 also holds round holes, so lamella and cracks count together as one
# slab, vacuum trapped inside the slab is a fault, and "cracks thin" is reported but kept out of the combined rules.
LIMITS = {"one piece": [0, 0.001, 0.01, 0.05], "one slab": [0, 0.001, 0.01, 0.05], "no vacuum inside": [0, 0.001, 0.01, 0.05], "cracks touch": [0, 0.1, 0.5, 0.9],
          "cracks thin": [5, 10, 20, 40], "cracks connected": [1, 2, 4, 8]}
OFF = np.inf


def measure(i):
    order = np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)      # Will's shuffle, so masks match his scores
    out = []
    for n, s in enumerate(np.array(list("ABCD"))[order]):
        mask = read(rows[i][f"label_{s}"])
        lam, crack = mask == 2, mask == 3
        blobs, pieces = ndi.label(lam)
        sizes = np.bincount(blobs.ravel())[1:]
        r = dict(image=i, mask=n, made_by=key[i][s], lamella_pieces=pieces, crack_px=int(crack.sum()))
        r["one piece"] = 1 - sizes.max() / sizes.sum()
        slab = lam | crack
        sizes = np.bincount(ndi.label(slab)[0].ravel())[1:]
        r["one slab"], r["slab_pieces"] = 1 - sizes.max() / sizes.sum(), len(sizes)
        r["no vacuum inside"] = ((mask == 4) & ndi.binary_fill_holes(slab)).sum() / slab.sum()
        if crack.any():
            r["cracks touch"] = (ndi.distance_transform_edt(~lam)[crack] > 5).mean()
            r["cracks thin"] = 4 * ndi.distance_transform_edt(crack)[crack].mean()
            r["cracks connected"] = ndi.label(crack)[1]
        else:
            r.update({"cracks touch": 0, "cracks thin": 0, "cracks connected": 0})
        out.append(r)
    return out


if __name__ == "__main__":
    start = time.time()
    with ProcessPoolExecutor(3) as pool:
        t = pd.DataFrame([r for out in pool.map(measure, DEV) for r in out])
    t.to_csv(HERE / "shape_rules_measured.csv", index=False, float_format="%.6g")
    print(f"{time.time() - start:.0f} s")
    print("\nWhat the rules measure, by who made the mask (crack rows: only masks with cracks)")
    print(t.groupby("made_by").agg(one_piece=("lamella_pieces", lambda v: (v == 1).mean()), one_slab=("slab_pieces", lambda v: (v == 1).mean()), vacuum_inside=("no vacuum inside", lambda v: (v > 0).mean()), has_cracks=("crack_px", lambda v: (v > 0).sum())).round(2).to_string())
    print(t[t.crack_px > 0].groupby("made_by")[["cracks touch", "cracks thin", "cracks connected"]].describe(percentiles=[.5]).T.round(2).to_string())

    n = len(DEV)
    grid = lambda c: t[c].to_numpy().reshape(n, 4)
    truth = grid("made_by") == "proofread"
    M = {r: grid(r).astype(float) for r in LIMITS}
    energy = np.array([json.load(open(ROOT / "workspaces/will/sweep-lamella/scores.json"))["energy_l1"][i] for i in DEV])
    fold = np.array([next(int(f[-1]) for f, ids in split["dev_folds"].items() if i in ids) for i in DEV])
    seq = np.array([SEQ[i] for i in DEV])
    seqs = np.unique(seq)
    rng = np.random.default_rng(0)
    inside = np.array([seq == s for s in seqs], float)
    draws = rng.multinomial(len(seqs), np.ones(len(seqs)) / len(seqs), size=4000)

    def interval(v):
        return np.percentile((draws @ (inside @ v)) / (draws @ inside.sum(1)), [2.5, 97.5])

    def thrown(setting):
        """setting = one limit per rule. A mask goes if it breaks any rule; nobody goes if all four would."""
        out = np.zeros((n, 4), bool)
        for r, limit in zip(LIMITS, setting):
            out |= M[r] > limit + 1e-12
        out[out.all(1)] = False
        return out

    def pick(out):
        s = np.where(out, -np.inf, energy)
        top = s == s.max(1, keepdims=True)
        return (top * truth).sum(1) / top.sum(1)

    BASE = pick(np.zeros((n, 4), bool))
    print(f"\nenergy_l1 alone: {BASE.mean():.1%}")

    def groups():
        g, size = {}, np.zeros(5)
        for s in sorted(rng.permutation(seqs), key=lambda s: -(seq == s).sum()):
            f = int(np.argmin(size + rng.uniform(0, 4, 5)))
            g[s] = f
            size[f] += (seq == s).sum()
        return np.array([g[s] for s in seq])

    OTHERS = [groups() for _ in range(100)]

    def fair(settings, g):
        hits, chosen = np.zeros(n), []
        for f in range(5):
            train = HITS[settings][:, g != f].mean(1)
            b = settings[int(np.argmax(np.round(train, 9)))]    # settings run from loose to strict, so ties go to loose
            hits[g == f] = HITS[b, g == f]
            chosen.append(b)
        return hits, chosen

    def combos(names, off=False):
        return [tuple(c) for c in itertools.product(*[(([OFF] if off else []) + LIMITS[r][::-1]) if r in names else [OFF] for r in LIMITS])]

    tests = {r: combos([r]) for r in LIMITS}
    old = ["one piece", "cracks touch", "cracks thin", "cracks connected"]
    new = ["one slab", "no vacuum inside", "cracks touch"]
    tests["first version, all four"] = combos(old)
    tests["second version, all three"] = combos(new)
    tests["second version, each may be switched off"] = combos(new, off=True)
    ALL = list(dict.fromkeys(s for v in tests.values() for s in v))
    OUT = [thrown(s) for s in ALL]
    HITS = np.array([pick(o) for o in OUT])
    table = []

    def row(name, kind, h, out=None, **extra):
        lo, hi = interval(h - BASE)
        r = dict(rule=name, kind=kind, hit=h.mean(), vs_energy_l1=(h - BASE).mean(), low=lo, high=hi, fixed=int((h > BASE).sum()), broken=int((h < BASE).sum()))
        if out is not None:
            r.update(images_where_it_acts=out.any(1).mean(), proofread_lost=(out & truth).any(1).mean(), lost_by_luck=out.sum(1).mean() / 4)
        table.append({**r, **extra})

    for r in LIMITS:
        for limit in LIMITS[r]:
            s = tuple(limit if q == r else OFF for q in LIMITS)
            broke = M[r] > limit + 1e-12
            row(r, f"limit {limit}", HITS[ALL.index(s)], OUT[ALL.index(s)], proofread_breaks=(broke & truth).any(1).mean(),
                models_break=(broke & ~truth).sum() / (3 * n), all_four_break=broke.all(1).mean())
    for label, names in (("first version, all four", old), ("second version, all three", new)):
        s = tuple(LIMITS[r][0] if r in names else OFF for r in LIMITS)
        row(label, "strictest limits", HITS[ALL.index(s)], OUT[ALL.index(s)])
    for name, settings in tests.items():
        idx = np.array([ALL.index(s) for s in settings])
        h, chosen = fair(idx, fold)
        out = np.zeros((n, 4), bool)
        for f, b in enumerate(chosen):
            out[fold == f] = OUT[b][fold == f]
        other = [fair(idx, g)[0].mean() for g in OTHERS]
        row(name, "FAIR TEST", h, out, versions=len(settings), other_groupings=np.mean(other), other_low=np.percentile(other, 5), other_high=np.percentile(other, 95),
            chosen=" | ".join(str(tuple(v for v in ALL[b] if v != OFF)) for b in chosen))
    table = pd.DataFrame(table)
    table.to_csv(HERE / "shape_rules.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 250)
    print(table[table.kind != "FAIR TEST"].drop(columns=["versions", "other_groupings", "other_low", "other_high", "chosen"]).to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    print(table[table.kind == "FAIR TEST"].drop(columns=["proofread_breaks", "models_break", "all_four_break", "kind"]).to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    for name in ("one piece", "one slab"):
        s = tuple(0.001 if q == name else OFF for q in LIMITS)
        h, o = HITS[ALL.index(s)], OUT[ALL.index(s)]
        for word, w in (("fixed", h > BASE), ("broken", h < BASE)):
            print(f"{name}, limit 0.001, {word}: " + ", ".join(f"{DEV[i]} ({seq[i]})" for i in np.flatnonzero(w)))
    s = tuple(0 if q == "no vacuum inside" else OFF for q in LIMITS)
    print("proofread masks with vacuum inside the slab:", t[(t.made_by == "proofread") & (t["no vacuum inside"] > 0)][["image", "no vacuum inside"]].to_string(index=False, header=False))
    print(f"\n{len(ALL)} different settings were scored in total (one of them is 'no rule')")
