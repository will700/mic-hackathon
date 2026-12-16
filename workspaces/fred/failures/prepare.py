"""Makes the files viewer.ipynb needs (about two minutes). Run once:  python prepare.py      Needs seeds_scores.npz from seeds.py.

split.csv           the 42 dev milling sequences in two fixed halves. look: Fred may open the images. check: only ever scored, never shown.
                    Drawn at random (seed 2026) until the halves match on images, 16 bit sequences and judge version 5's failures.
base_measures.json  measure -> image -> score of each mask by maker (higher = better)
differences.csv     look half only: how each model mask differs from the proofread mask, in full resolution pixels
"""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "standalone"))
from per_class import DEV, MODELS, NAMES, SEQ, key, read, rows
from physics_only import pt_band


def mask(i, who):
    return read(rows[i]["label_" + next(s for s in "ABCD" if key[i][s] == who)]).astype(int)


def make_split(bits, failed):
    """Random halves, kept only if they match on images, 16 bit sequences, and judge version 5's failures (all and 16 bit, per image and per sequence)."""
    t = pd.DataFrame(dict(sequence=[SEQ[i] for i in DEV], images=1, bits=bits, failures=failed)).groupby("sequence", as_index=False).agg(images=("images", "sum"), bits=("bits", "first"), failures=("failures", "sum"))
    share, b16 = t.failures / t.images, (t.bits == 16).to_numpy()
    rng = np.random.default_rng(2026)
    while True:
        look = np.zeros(len(t), bool)
        for b in (b16, ~b16):
            look[rng.permutation(np.flatnonzero(b))[: b.sum() // 2]] = True
        gap = lambda v, use=True: abs(v[look & use].sum() - v[~look & use].sum())
        if gap(t.images) <= 2 and gap(t.failures) == 0 and gap(t.failures, b16) == 0 and gap(t.images, b16) <= 3 and gap(share) <= 1:
            break
    t.insert(1, "half", np.where(look, "look", "check"))
    return t


def differences(i):
    t = mask(i, "proofread")
    edge = np.zeros(t.shape, bool)
    edge[1:] |= t[1:] != t[:-1]
    edge[:-1] |= t[1:] != t[:-1]
    edge[:, 1:] |= t[:, 1:] != t[:, :-1]
    edge[:, :-1] |= t[:, 1:] != t[:, :-1]
    deep = ndi.distance_transform_edt(~edge) > 5
    out = []
    for m in MODELS:
        p = mask(i, m)
        w = t != p
        pairs = np.bincount(t[w] * 5 + p[w], minlength=25)
        material = [int((w & ((t == k) | (p == k))).sum()) for k in range(1, 5)]
        a, b = divmod(int(pairs.argmax()), 5)
        out.append(dict(image=i, model=m, wrong=int(w.sum()), deep=int((w & deep).sum()), biggest=f"{NAMES[a]} marked as {NAMES[b]}",
                        material=NAMES[1 + int(np.argmax(material))], **{NAMES[k + 1]: v for k, v in enumerate(material)}))
    return out


if __name__ == "__main__":
    z = np.load(HERE / "seeds_scores.npz")
    assert list(z["ids"]) == DEV
    made, fit, border = z["made"], z["fit"], z["border"]
    if not (HERE / "split.csv").exists():                   # never redraw it: Fred has seen the look half
        make_split(z["bits"], made[np.arange(len(DEV)), (fit[:, 0] - border).argmax(1)] != "proofread").to_csv(HERE / "split.csv", index=False)
    split = pd.read_csv(HERE / "split.csv")
    print(split.groupby(["half", "bits"]).agg(sequences=("sequence", "size"), images=("images", "sum"), failures=("failures", "sum")).to_string())
    shape = pd.read_csv(HERE.parent / "standalone/shape_rules_measured.csv").sort_values(["image", "mask"])
    assert (shape.made_by.to_numpy().reshape(-1, 4) == made).all()
    grid = lambda c: shape[c].to_numpy().reshape(-1, 4)
    look = set(split.sequence[split.half == "look"])
    with ProcessPoolExecutor(3) as pool:
        band = np.array([[v[0] for v in r] for r in pool.map(pt_band, DEV)])
        pd.DataFrame([r for d in pool.map(differences, [i for i in DEV if SEQ[i] in look]) for r in d]).to_csv(HERE / "differences.csv", index=False)
    M = {"image fit with short border (judge version 5)": fit[:, 0] - border, "image fit with short border, every pixel": fit[:, 20] - border, "image fit only, every pixel": fit[:, 20],
         "short border only": -border, "lamella in one piece": -np.maximum(grid("one piece") - 0.001, 0), "no vacuum trapped in the lamella": -grid("no vacuum inside"),
         "cracks touch the lamella": -grid("cracks touch"), "Pt runs along the lamella": band}
    json.dump({n: {i: dict(zip(w.tolist(), map(float, r))) for i, w, r in zip(DEV, made, v)} for n, v in M.items()}, open(HERE / "base_measures.json", "w"))
