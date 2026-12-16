"""Lamellae: flat images with five materials. From judge_v6.py: _several_lamella, _energy_v6 (checks.image_fit) and _few_lamella.

Three or more masks: the first one is the mask that fits the image best where the masks differ, and a mask whose lamella is in pieces comes
after those in one piece (Fred's rule). The others follow by how far each agrees with the rest. The score comes from how far the first one agrees.
One or two masks: each is judged alone, by five checks of its shape and its borders. A person decides. With the reference model, the
map says how unlikely the model finds what the mask says."""
import numpy as np
from scipy import ndimage as ndi
from . import MODES, N, ONE_PIECE, CFG, back, between, checks, reference, one_mask, person, smaller, squash, unit

DOWN = CFG["lamella"]["down"]
NAMES = ("background", "platinum", "lamella", "crack", "vacuum")


def pieces(share, what):
    return f"The {what} is in pieces: {100 * share:.1f}% of it lies outside its biggest piece." if share > ONE_PIECE else f"The {what} is in one piece."


def settle(out, agree):
    """Accept, ask or send back, by the share of good masks among those we tested that agreed as much as the first one does."""
    L, top = N["lamella"], int(np.argmax([r["rank_score"] for r in out])); q = out[top]["quality"]
    back_ = q <= L["reject_below"] + 5e-5
    return {"masks": out, "verdict": {m: "accept" if q >= L["accept_from"][m] else "reject" if back_ else "review" for m in MODES},
            "why": f"{'Even the' if back_ else 'The'} best mask agrees with the others in {'only ' if back_ else ''}{100 * agree[top]:.1f}% of its pixels. Of the masks we tested that agreed as much, {100 * q:.0f} in 100 were good."}


def several(image, masks, bits16):
    img, ms = smaller(image, masks, DOWN); n, L = len(ms), N["lamella"]
    q25, q50, q75 = np.percentile(img, [25, 50, 75])
    img = np.clip((img - q50) / (q75 - q25 + 1e-9), -4, 4).astype(np.float32) if q75 - q25 > 1e-6 else between(img)
    agree = [float(np.mean([(m == o).mean() for j, o in enumerate(ms) if j != i])) for i, m in enumerate(ms)]
    fits, likely, differ, cracks = checks.image_fit(img, ms, 3 if bits16 else 0)
    share = [checks.loose(m, 2) for m in masks]; split = [s > ONE_PIECE for s in share]
    behind = [s and not all(split) for s in split]
    top = int(np.argmax(np.where(behind, fits - 10 * max(float(np.ptp(fits)), 1) - 1e6, fits)))
    rank = np.ones(n)
    for place, i in enumerate(sorted((i for i in range(n) if i != top), key=lambda i: (not behind[i], agree[i], fits[i])), 1):
        rank[i] = place / (n + 1)
    place, trust, out = fits.argsort().argsort(), np.array([.5 + .5 * a for a in agree], np.float32), []
    for i, m in enumerate(ms):
        rest = [j for j in range(n) if j != i]
        map = sum(trust[j] * (ms[j] != m).astype(np.float32) for j in rest) / max(float(trust[rest].sum()), 1e-6)
        if likely is not None:  # where the masks differ, also how unlikely the image finds this one
            odd = np.zeros(m.shape, np.float32); odd[differ] = 1 - likely[np.arange(len(likely)), np.clip(m[differ], 0, 4)]
            map = .8 * map + .2 * odd
        out.append(one_mask(rank[i], unit(np.interp(agree[i], L["iso_x"], L["iso_y"])), back(map, DOWN, image.shape),
                            fit=((place[i] + 1) / (n + 1), f"Where the masks differ, {'this one fits the image best' if i == top else 'another one fits the image better'}."),
                            shape=(1 - min(100 * share[i], 1), pieces(share[i], "lamella") + (" It has cracks that no other mask has." if cracks[i] else "")),
                            others=(agree[i], f"{100 * agree[i]:.1f}% of its pixels are the same as in the other masks.")))
    return settle(out, agree)


# The middle and the spread of each check over the masks of our dev images: LAMELLA_1M_STATS in judge_v6.py
USUAL = {"crumbs": (-0.023341, 0.181303), "lamella": (0.0, 5.3e-05), "platinum": (0.0, 0.0), "holes": (0.0, 3.6e-05), "edge": (0.704776, 0.067609)}


def few(image, masks, with_model):
    img, ms = smaller(image, masks, DOWN); img = between(img); ctx = checks.features(img, CFG["lamella"]["spacing"]); out = []
    likely, drawn = reference.reference(image, "lamella") if with_model else (None, None)
    for i, (m, full) in enumerate(zip(ms, masks)):
        crumbs, edge = checks.shape_frag(m, ctx, frag=[1, 2, 4], fg=[2]), checks.fit_edge(m, ctx); on = edge["value"] / (1 + edge["value"])
        loose = {"lamella": checks.loose(full, 2), "platinum": checks.loose(full, 1)}
        holes = int((ndi.binary_fill_holes(m == 2) & (m != 2) & (m != 3)).sum())
        values = {"crumbs": crumbs["value"], "lamella": -loose["lamella"], "platinum": -loose["platinum"], "holes": -holes / max(int((m == 2).sum()), 1), "edge": on}
        z = {k: float(np.clip((v - USUAL[k][0]) / (USUAL[k][1] + 1e-6), -4, 4)) for k, v in values.items()}
        shape = min((z["lamella"], pieces(loose["lamella"], "lamella")), (z["platinum"], pieces(loose["platinum"], "platinum")),
                    (z["holes"], "The lamella has holes that are not marked as cracks." if holes else "The lamella has no holes but cracks."), (z["crumbs"], crumbs["reason"]))[1]
        if with_model:
            map = (1 - np.take_along_axis(likely, np.clip(full, 0, 4)[None].astype(np.int64), 0)[0]).astype(np.float16)
            says = reference.same(full, drawn, NAMES)
        else:
            map, says = ndi.maximum_filter((ndi.morphological_gradient(full, size=3) > 0).astype(np.float32), 11).astype(np.float16), edge["reason"]  # errors are mostly near a border
        with_other = None
        if len(ms) == 2:
            same = float((m == ms[1 - i]).mean())
            with_other = same, f"{100 * same:.1f}% of its pixels are the same as in the other mask. This does not say which of the two is right."
        out.append(one_mask(squash(list(z.values())), None, map, fit=(on, says), shape=(squash([v for k, v in z.items() if k != "edge"]), shape), others=with_other))
    return {"masks": out, **person(masks)}
