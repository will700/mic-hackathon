"""What should we fix first? 132 dev images, full resolution.

Run:  python priorities.py       (a few minutes; needs match_brightness.csv and shape_rules_measured.csv)

Part 1  Which pixels do the models get wrong? Proofread material against model material, counted in pixels.
        "Deep" wrong pixels are over 5 px from any proofread border, so they are not just a wobbly line.
Part 2  How often does each check point at the wrong mask? Counted per image, and with each milling sequence counted once.
Part 3  For each kind of deep mistake: how big, how widespread, and how much of it our checks miss.
"""
import itertools
import json
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy import ndimage as ndi

import error_maps as em
from per_class import DEV, HERE, MODELS, NAMES, ROOT, SEQ, key


def one_image(i):
    img, g, masks = em.load(i)
    truth = masks["proofread"]
    edge = np.zeros(truth.shape, bool)
    for ax in (0, 1):
        d = np.diff(truth.astype(int), axis=ax) != 0
        edge |= np.pad(d, [(0, 1), (0, 0)] if ax == 0 else [(0, 0), (0, 1)]) | np.pad(d, [(1, 0), (0, 0)] if ax == 0 else [(0, 0), (1, 0)])
    deep = ndi.distance_transform_edt(~edge) > 5
    all_wrong = np.all([masks[m] != truth for m in MODELS], axis=0)
    conf, blobs, agree = [], [], []
    for m in MODELS:
        mask = masks[m]
        weak = em.stretches(mask, g, 40)
        for a, b in itertools.permutations(range(5), 2):
            w = (truth == a) & (mask == b)
            if not w.any():
                continue
            conf.append((i, SEQ[i], m, NAMES[a], NAMES[b], int(w.sum()), int((w & deep).sum()), int((w & deep & all_wrong).sum())))
            lab, n = ndi.label(w)
            size = np.bincount(lab[w & deep], minlength=n + 1)
            if size[1:].max(initial=0) < 50:
                continue
            near = ndi.maximum_filter(np.where(size[lab] >= 50, lab, 0), 11)
            hit, count = np.zeros(n + 1, bool), np.zeros(n + 1, int)
            for _, pts, s in weak:
                for q in np.unique(near[tuple(np.round(pts).astype(int).T)]):
                    count[q] += 1
                    hit[q] |= s < 0.3
            blobs += [(i, SEQ[i], m, NAMES[a], NAMES[b], int(size[q]), bool(hit[q]), 1 - (1 - 0.123) ** count[q]) for q in range(1, n + 1) if size[q] >= 50]
        for k in range(1, 5):                           # agreement with the other two models only, so the answer is not used
            d = []
            for o in MODELS:
                t = (mask == k).sum() + (masks[o] == k).sum()
                if o != m:
                    d.append(2 * ((mask == k) & (masks[o] == k)).sum() / t if t else np.nan)
            agree.append((i, m, NAMES[k], np.mean(d)))
    return conf, blobs, agree


if __name__ == "__main__":
    start = time.time()
    with ProcessPoolExecutor(3, initializer=em.set_method, initargs=("step",)) as pool:
        done = list(pool.map(one_image, DEV))
    cols = ["image", "sequence", "model", "truth", "said"]
    c = pd.DataFrame([r for d in done for r in d[0]], columns=cols + ["wrong", "deep", "deep_all_three"])
    b = pd.DataFrame([r for d in done for r in d[1]], columns=cols + ["deep", "found", "luck"])
    ag = pd.DataFrame([r for d in done for r in d[2]], columns=["image", "model", "material", "agree"])
    c.to_csv(HERE / "priorities_confusion.csv", index=False)
    print(f"{time.time() - start:.0f} s")
    show = lambda d, **k: print(d.to_string(float_format=lambda v: f"{v:.3f}", **k))

    print("\nPART 1. Wrong pixels, share of all wrong pixels (rows: proofread, columns: model)")
    tot = c.wrong.sum()
    order = list(NAMES.values())
    for name, d in [("all models", c)] + [(m, c[c.model == m]) for m in MODELS]:
        print(f"{name}: {d.wrong.sum():,} wrong pixels, {d.wrong.sum() / (len(DEV) * 1024 * 1536 * d.model.nunique()):.2%} of all; deep {d.deep.sum() / d.wrong.sum():.0%}")
        show((d.pivot_table(index="truth", columns="said", values="wrong", aggfunc="sum", fill_value=0) / d.wrong.sum()).reindex(index=order, columns=order).round(3))
    print("\nWrong pixels touching each material (either side), and deep ones")
    for k in order:
        x = c[(c.truth == k) | (c.said == k)]
        print(f"   {k:10} {x.wrong.sum() / tot:.0%} of wrong, {x.deep.sum() / c.deep.sum():.0%} of deep")
    for what in ("wrong", "deep"):
        im, sq = (c.groupby(k)[what].sum().sort_values(ascending=False) for k in ("image", "sequence"))
        n = pd.Series(SEQ).loc[DEV].value_counts()
        print(f"{what}: top 5 images {im[:5].sum() / im.sum():.0%}, top 10 {im[:10].sum() / im.sum():.0%}; top 5 sequences {sq[:5].sum() / sq.sum():.0%}: " +
              ", ".join(f"{s} {v / sq.sum():.0%} ({n[s]} images)" for s, v in sq[:8].items()))

    print("\nPART 2a. Picking the proofread mask out of 4 (luck: fails 75%)")
    saved = json.load(open(ROOT / "workspaces/will/sweep-lamella/scores.json"))
    shape = pd.read_csv(HERE / "shape_rules_measured.csv").sort_values(["image", "mask"])
    made = shape.made_by.to_numpy().reshape(-1, 4)
    out = shape["one piece"].to_numpy().reshape(-1, 4)
    S = {n: np.array([saved[n][i] for i in DEV], float) for n in ["energy_l1", "fit_intensity3", "neg_vacuum_area", "boundary_smooth", "neg_specks", "agree_pixels"] + [x for x in saved if "edge" in x]}
    S["one piece (0.1% allowed)"] = -(out > 0.001).astype(float)
    bad = (out > 0.001) & ~(out > 0.001).all(1)[:, None]
    S["one piece, then energy_l1"] = np.where(bad, -1e300, S["energy_l1"])
    seq = np.array([SEQ[i] for i in DEV])
    rows2 = []
    for n, s in S.items():
        top = s == s.max(1, keepdims=True)
        fail = 1 - (top * (made == "proofread")).sum(1) / top.sum(1)
        rows2.append(dict(job="pick proofread", material="whole mask", check=n, images=len(fail), fails=fail.mean(), fails_by_sequence=pd.Series(fail).groupby(seq).mean().mean()))
    show(pd.DataFrame(rows2).sort_values("fails"), index=False)

    print("\nPART 2b. Naming the worst of the 3 models, per material (luck: fails 67%)")
    e = pd.read_csv(HERE / "match_brightness.csv").merge(ag, on=["image", "model", "material"])
    e = e.merge(shape.rename(columns={"made_by": "model"})[["image", "model", "one piece"]], on=["image", "model"])
    e["one piece"] = -e["one piece"]
    place = {(i, w): n for i, r in zip(DEV, made) for n, w in enumerate(r)}
    for n in ["energy_l1", "neg_specks", "neg_vacuum_area"]:
        e[n] = [saved[n][i][place[i, m]] for i, m in zip(e.image, e.model)]
    e["always model_2"] = -(e.model == "model_2").astype(float)
    part = []
    for k in ["Pt", "lamella", "cracks", "vacuum"]:
        D = e[e.material == k].pivot(index="image", columns="model", values="dice")
        D = D[D.notna().all(axis=1) & (D.max(axis=1) - D.min(axis=1) > 0.001)]
        worst = np.isclose(D, D.min(axis=1).to_numpy()[:, None])
        for label, n in [("edges", "plain"), ("image fit (own labels)", "fit"), ("agreement with other 2 models", "agree"), ("one piece", "one piece"), ("energy_l1 (whole mask)", "energy_l1"),
                         ("specks (whole mask)", "neg_specks"), ("vacuum area (whole mask)", "neg_vacuum_area"), ("always model_2", "always model_2")]:
            if n == "one piece" and k != "lamella":
                continue
            G = e[e.material == k].pivot(index="image", columns="model", values=n).loc[D.index].fillna(-np.inf).to_numpy()
            low = G == G.min(1, keepdims=True)
            fail = 1 - (low * worst).sum(1) / low.sum(1)
            part.append(dict(job="name the worst", material=k, check=label, images=len(fail), fails=fail.mean(), fails_by_sequence=pd.Series(fail).groupby([SEQ[i] for i in D.index]).mean().mean()))
    part = pd.DataFrame(part)
    for v in ("fails", "fails_by_sequence"):
        print(v); show(part.pivot(index="check", columns="material", values=v)[["Pt", "lamella", "cracks", "vacuum"]])
    pd.concat([pd.DataFrame(rows2), part]).to_csv(HERE / "priorities_checks.csv", index=False, float_format="%.4f")

    print("\nPART 3. Kinds of deep mistake. 'missed by map' = share of pixels in patches with no flagged border; 'luck' = the same for random flags")
    g = []
    for (a, s), d in c.groupby(["truth", "said"]):
        x = b[(b.truth == a) & (b.said == s)]
        if not len(x):
            continue
        sq = d.groupby("sequence").deep.sum()
        px = x.deep / x.deep.sum()
        g.append(dict(truth=a, said=s, share_of_deep=d.deep.sum() / c.deep.sum(), sequences=int((sq > 500).sum()), images=int((d.groupby("image").deep.sum() > 500).sum()), top_sequence=sq.max() / sq.sum(),
                      model_1=d[d.model == "model_1"].deep.sum() / d.deep.sum(), model_2=d[d.model == "model_2"].deep.sum() / d.deep.sum(), model_3=d[d.model == "model_3"].deep.sum() / d.deep.sum(),
                      all_three_wrong=d.deep_all_three.sum() / d.deep.sum(), patches=len(x), missed_by_map=1 - (px * x.found).sum(), missed_by_luck=1 - (px * x.luck).sum(), patches_missed=1 - x.found.mean(), patches_missed_luck=1 - x.luck.mean()))
    g = pd.DataFrame(g).sort_values("share_of_deep", ascending=False)
    g.to_csv(HERE / "priorities_mistakes.csv", index=False, float_format="%.4f")
    show(g.head(12), index=False)
    print(f"all patches: {len(b)}; pixels missed by the map {1 - b.deep[b.found].sum() / b.deep.sum():.0%}, by luck {(b.deep * (1 - b.luck)).sum() / b.deep.sum():.0%}; patches missed {1 - b.found.mean():.0%}, by luck {1 - b.luck.mean():.0%}")
