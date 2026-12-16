"""Name the kind of damage in one placenta mask, from the vote of the other masks (no true label needed).

damage_kinds(mask, others) -> dict(value, reason, kinds, map) in the overnight technique format (`../overnight/techniques.py`).
The difference between the mask and the vote of the others is split, voxel by voxel, into six kinds:

  thinner at the edges  missing, in an even shell under the tissue surface. The shell's depth is measured, not set: the median distance
                        from the vote's surface to the mask (0 when most of the surface is covered, however much is bitten out elsewhere)
  small holes           missing, deeper than the shell, thin
  chunks missing        missing, deeper than the shell, thick (survives an opening with a ball of `radius` voxels): the square and round bites
  wider at the edges    extra, in an even band outside the surface (depth measured the same way), or thin
  blobs added           extra, beyond the band, thick
  loose specks          extra, in pieces of the mask that do not touch the voted tissue at all

The vote is "at least 3 of the other masks" (the placenta setting of `../dayrun/e10/reasons.py` and the best map in the placenta signal sweep):
the given placenta masks mostly leave tissue out, so a plain majority is too thin. Work on the half-size volume the judge uses.
"""
import numpy as np, scipy.ndimage as ndi

KINDS = ["thinner at the edges", "small holes", "chunks missing", "wider at the edges", "blobs added", "loose specks"]
S6 = ndi.generate_binary_structure(3, 1)


def vote(others, k=3):
    return np.sum([o > 0 for o in others], 0) >= min(k, max(1, (len(others) + 1) // 2))


def split(mask, ref, radius=2):
    """label map (0 = same, 1..6 = KINDS) of mask against ref, and the two even depths in voxels (how far the mask sits inside / outside the reference surface)"""
    mask, ref = mask > 0, ref > 0
    ball = ndi.iterate_structure(S6, radius)
    missed, extra = ref & ~mask, mask & ~ref
    out = np.zeros(mask.shape, np.uint8)
    # even shrinkage: the median distance from the reference's surface to the mask (0 when most of the surface is covered, whatever is bitten out elsewhere)
    surf = ref & ~ndi.binary_erosion(ref, S6); t = float(np.median(ndi.distance_transform_edt(~mask)[surf])) if surf.any() else 0.0
    depth = ndi.distance_transform_edt(ref)                    # how deep inside the reference tissue a voxel lies
    shell = missed & (depth <= t + 1)                          # the even shell, plus one voxel of ragged edge
    rest = missed & ~shell; chunks = ndi.binary_opening(rest, ball)
    out[shell] = 1; out[rest & ~chunks] = 2; out[chunks] = 3
    lm, _ = ndi.label(mask, S6); hit = np.unique(lm[ref & mask]); loose = mask & ~np.isin(lm, hit)
    msurf = mask & ~ndi.binary_erosion(mask, S6); out_d = ndi.distance_transform_edt(~ref)
    u = float(np.median(out_d[msurf])) if msurf.any() else 0.0
    ex = extra & ~loose; band = ex & (out_d <= u + 1); blobs = ndi.binary_opening(ex & ~band, ball)
    out[ex] = 4; out[blobs] = 5; out[loose] = 6
    return out, t, u


def shares(mask, ref, radius=2):
    """each kind's voxels as a share of the reference tissue"""
    lab, t, u = split(mask, ref, radius); n = max(int((ref > 0).sum()), 1)
    return np.bincount(lab.ravel(), minlength=7)[1:] / n, lab


def sentence(s, who, small=0.05):
    tot = float(s.sum()); o = np.argsort(-s)
    if tot < small: return f"close to {who}: differs in {100 * tot:.0f}% of the tissue"
    txt = f"{KINDS[o[0]]} ({100 * s[o[0]]:.0f}% of the tissue)"
    if s[o[1]] >= max(small / 2, 0.5 * s[o[0]]): txt += f", then {KINDS[o[1]]} ({100 * s[o[1]]:.0f}%)"
    return f"against {who}: {txt}"


def damage_kinds(mask, others, radius=2):
    ref = vote(others); s, lab = shares(mask, ref, radius)
    return {"value": -float(s.sum()), "reason": sentence(s, f"the vote of the other {len(others)} masks"),
            "kinds": dict(zip(KINDS, map(float, s))), "main": KINDS[int(s.argmax())], "map": lab}
