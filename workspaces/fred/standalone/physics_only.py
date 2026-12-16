"""How well do obvious physical rules alone pick the proofread mask out of 4? (Fred, out of interest.)

Run:  python physics_only.py      (about a minute; 132 dev images; needs shape_rules_measured.csv from shape_rules.py)

Fixed before any result was seen:
  Rules, each on one mask:
    one piece    lamella and cracks together are one piece; up to 0.1% outside the biggest piece is ignored
    no vacuum    no vacuum enclosed by lamella and cracks
    Pt band      share of the lamella's columns where Pt lies within 5 px of its top edge, or of its bottom edge (the better side)
    cracks       no crack pixels more than 5 px from the lamella
    smooth       smooth borders (Will's boundary_smooth)
    specks       few specks (Will's neg_specks)
  Main method:   rank the 4 masks on each rule (ties share the average rank), add the six ranks, highest total wins. Nothing to tune.
  Second method: count broken rules, fewest wins, ties share the credit. Limits are chosen on 4 groups of milling sequences, scored on the 5th.
Left out: image fit, agreement, and vacuum area (that one was found by looking at the answers).
"""
import itertools
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from per_class import DEV, HERE, ROOT, SEQ, key, read, rows, split

RULES = ["one piece", "no vacuum", "Pt band", "cracks", "smooth", "specks"]


def pt_band(i):
    out = []
    for s in np.array(list("ABCD"))[np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)]:      # Will's shuffle
        mask = read(rows[i][f"label_{s}"])
        lam, pt = mask == 2, mask == 1
        cols = np.flatnonzero(lam.sum(0) >= 20)
        near = []
        for a, b in ((lam, pt), (lam[::-1], pt[::-1])):
            edge = a.argmax(0)[cols]
            near.append(np.mean([b[max(0, e - 5):e, c].any() for e, c in zip(edge, cols)]))
        out.append((max(near), int(np.argmax(near)), pt.any()))
    return out


if __name__ == "__main__":
    t = pd.read_csv(HERE / "shape_rules_measured.csv").sort_values(["image", "mask"])
    n = len(DEV)
    assert list(t.image.unique()) == DEV
    grid = lambda c: t[c].to_numpy().reshape(n, 4)
    made = grid("made_by")
    truth = made == "proofread"
    assert all(key[i][s] == w for i, r in zip(DEV, made) for s, w in zip(np.array(list("ABCD"))[np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)], r))
    saved = json.load(open(ROOT / "workspaces/will/sweep-lamella/scores.json"))
    will = lambda c: np.array([saved[c][i] for i in DEV], float)
    with ProcessPoolExecutor(3) as pool:
        band = np.array(list(pool.map(pt_band, DEV)), float)
    S = dict(zip(RULES, [-np.maximum(grid("one slab") - 0.001, 0), -grid("no vacuum inside"), band[..., 0], -grid("cracks touch"), will("boundary_smooth"), will("neg_specks")]))
    energy = will("energy_l1")
    one = grid("one piece") > 0.001
    one[one.all(1)] = False

    seq = np.array([SEQ[i] for i in DEV])
    seqs = np.unique(seq)
    fold = np.array([next(int(f[-1]) for f, ids in split["dev_folds"].items() if i in ids) for i in DEV])
    inside = np.array([seq == s for s in seqs], float)
    draws = np.random.default_rng(0).multinomial(len(seqs), np.ones(len(seqs)) / len(seqs), size=4000)

    def pick(s):
        top = np.isclose(s, s.max(1, keepdims=True), rtol=0, atol=1e-12) if np.abs(s[np.isfinite(s)]).max() < 100 else s == s.max(1, keepdims=True)
        return (top * truth).sum(1) / top.sum(1), top.sum(1) > 1

    def both(v):
        per = inside @ v / inside.sum(1)
        return v.mean(), np.percentile((draws @ (inside @ v)) / (draws @ inside.sum(1)), [2.5, 97.5]), per.mean(), np.percentile(draws @ per / len(seqs), [2.5, 97.5])

    ranks = {r: rankdata(v, axis=1) for r, v in S.items()}
    total = lambda names: sum(ranks[r] for r in names)
    main, tie = pick(total(RULES))

    smooth_q = lambda train: np.quantile(S["smooth"][train], [0.25, 0.5, 0.75])
    settings = list(itertools.product([0, 0.001, 0.01], [0.5, 0.8, 0.9], [0, 0.1, 0.5], [0, 2, 10], [0, 1, 2]))
    second, tie2, chosen = np.zeros(n), np.zeros(n, bool), []
    for f in range(5):
        q = smooth_q(fold != f)
        res = []
        for v, p, c, k, m in settings:
            broken = (S["one piece"] < 0).astype(int) + (S["no vacuum"] < -v) + (S["Pt band"] < p) + (S["cracks"] < -c) + (S["specks"] < -k) + (S["smooth"] < q[m])
            res.append(pick(-broken.astype(float)))
        b = int(np.argmax([np.round(h[fold != f].mean(), 9) for h, _ in res]))
        chosen.append(settings[b])
        second[fold == f], tie2[fold == f] = res[b][0][fold == f], res[b][1][fold == f]

    base = pick(energy)[0]
    table = [("guessing", np.full(n, .25), np.ones(n, bool)), ("physics only, rank sum (main)", main, tie), ("physics only, broken rules counted", second, tie2), ("image fit only (energy_l1)", *pick(energy)),
             ("one piece, then image fit", *pick(np.where(one, -1e300, energy)))]
    out = []
    for name, h, ti in table:
        a, (l, u), b, (l2, u2) = both(h)
        d, (dl, du), e, (el, eu) = both(h - base)
        out.append(dict(method=name, per_image=a, lo=l, hi=u, per_sequence=b, seq_lo=l2, seq_hi=u2, ties=ti.mean(), vs_fit=d, vs_lo=dl, vs_hi=du, vs_fit_seq=e, vs_seq_lo=el, vs_seq_hi=eu))
    out = pd.DataFrame(out)
    out.to_csv(HERE / "physics_only.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 250)
    F = dict(index=False, float_format=lambda v: f"{v:.3f}")
    print(out.to_string(**F))
    print("limits chosen (vacuum, Pt, cracks, specks, smooth quarter):", chosen)

    print("\nEach rule alone, and the rank sum without it (looked at afterwards, not used to choose anything)")
    print(pd.DataFrame([dict(rule=r, alone=pick(S[r])[0].mean(), alone_seq=both(pick(S[r])[0])[2], ties=pick(S[r])[1].mean(), all_four_tie=(np.ptp(S[r], 1) == 0).mean(),
                             without=pick(total([q for q in RULES if q != r]))[0].mean(), without_seq=both(pick(total([q for q in RULES if q != r]))[0])[2]) for r in RULES]).to_string(**F))
    four = pick(total(RULES[:4]))
    print("the four true shape rules only (no smooth, no specks):", both(four[0]), "ties", four[1].mean())
    print("who the rank sum picks:", {m: round(float(((total(RULES) == total(RULES).max(1, keepdims=True)) * (made == m) / (total(RULES) == total(RULES).max(1, keepdims=True)).sum(1, keepdims=True)).sum() / n), 3) for m in ["proofread", "model_1", "model_2", "model_3"]})
    print("Pt band: median cover by maker", {m: round(float(np.median(band[..., 0][made == m])), 3) for m in ["proofread", "model_1", "model_2", "model_3"]}, "| better side is the bottom in", round(band[..., 1].mean(), 2), "| masks without Pt", int((band[..., 2] == 0).sum()))
    w, e = main > .5, base > .5
    print(f"physics right and image fit wrong: {(w & ~e).sum()} images in {len(set(seq[w & ~e]))} sequences; fit right, physics wrong: {(e & ~w).sum()}; both right {(w & e).sum()}; neither {(~w & ~e).sum()}")
    print(f"versions: 1 rank sum, {len(settings)} limit settings for the second method")
