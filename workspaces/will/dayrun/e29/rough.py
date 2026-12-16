# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E29 (test queue rough-borders-alone): does border roughness alone (shape_rough: border length for the size; higher = rougher) find 3D masks with fuzzy areas?
(a) Planted: in every given vesicle / placenta mask (loop + sealed), 1 or 3 fuzzy patches: balls (radius 12 voxels) centred on the border, inside which voxels
    within 2 voxels of the border flip with probability 0.5. Paired: share of masks where the fuzzy copy is rougher; the true Dice lost (against the vote).
(b) Real: shape_rough alone on the given masks, one at a time, against the vote: spot (worst quarter) and order inside a volume (lower = better).
Placenta at 2x down (as the judge measures it). Seeded by volume.
usage (repo root): uv run workspaces/will/dayrun/e29/rough.py [WORKERS] -> e29/report_e29.md"""
import os, sys
import numpy as np, pandas as pd, scipy.ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "../e1")); sys.path.insert(0, os.path.join(REPO, "workspaces/will/overnight"))


def fuzz(m, k, rng, r=12):
    m = m.copy(); band = ndi.binary_dilation(m, iterations=2) & ~ndi.binary_erosion(m, iterations=2)
    b = np.argwhere(m & ~ndi.binary_erosion(m))
    if not len(b): return m
    zz, yy, xx = np.ogrid[: m.shape[0], : m.shape[1], : m.shape[2]]
    for c in b[rng.choice(len(b), k, replace=False)]:
        lo = np.maximum(c - r, 0); hi = np.minimum(c + r + 1, m.shape); sl = tuple(slice(a, b_) for a, b_ in zip(lo, hi))
        ball = ((zz[sl[0]] - c[0]) ** 2 + (yy[:, sl[1]] - c[1]) ** 2 + (xx[:, :, sl[2]] - c[2]) ** 2) <= r * r
        flip = ball & band[sl] & (rng.random(ball.shape) < .5); m[sl] = np.where(flip, ~m[sl], m[sl])
    return m


def one(args):
    c, ds = args
    import techniques as T, evaluate as E
    from sam_checks import volume
    import json
    z = np.load(f"{E.OW}/t1/cache/{c}.npz"); sh = tuple(z["shape"]); vote = np.unpackbits(z["vote"], axis=-1)[..., : sh[-1]] > 0
    img, M = volume(c, ds); rng = np.random.default_rng(int.from_bytes(c.encode(), "little") % 2**32); out = []
    dice = lambda a: 2 * (a & vote).sum() / max(a.sum() + vote.sum(), 1)
    for k, (s, m) in M.items():
        if s != "given": continue
        m = m > 0; r0 = T.shape_rough(img, m.astype(np.uint8), {})["value"]; row = dict(case=c, ds=ds, mask=k, rough=r0, dice=dice(m))
        for n in (1, 3):
            f = fuzz(m, n, rng); row[f"rough_f{n}"] = T.shape_rough(img, f.astype(np.uint8), {})["value"]; row[f"dice_f{n}"] = dice(f)
        out.append(row)
    return out


if __name__ == "__main__":
    import evaluate as E
    from sam_checks import cases
    from multiprocessing import Pool
    Q = E.truth_table()
    jobs = [(c, ds) for ds in ("vesicle", "placenta") for c in cases(ds) if Q[(Q.case == c)].part.iloc[0] != "labelled"]
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 8) as p: R = pd.DataFrame([r for rr in p.map(one, jobs) for r in rr])
    out = ["# E29: border roughness alone and fuzzy areas (given 3D masks, loop + sealed, truth = vote)", ""]
    for ds, D in R.groupby("ds"):
        out += [f"## {ds}: {D.case.nunique()} volumes, {len(D)} masks", ""]
        for n in (1, 3):
            out.append(f"- {n} fuzzy patch{'es' if n > 1 else ''}: the fuzzy copy is rougher in {(D[f'rough_f{n}'] > D.rough).mean():.0%} of masks; "
                       f"roughness up {np.median(D[f'rough_f{n}'] / D.rough - 1):.1%} (median), true Dice down {np.median(D.dice - D[f'dice_f{n}']):.4f}")
        bad = (D.dice < D.dice.quantile(.25)).values; s = -D.rough.values
        u = D.case.unique(); rng = np.random.default_rng(0); ix = {k: np.flatnonzero(D.case.values == k) for k in u}
        bs = [E.auroc(s[b], bad[b]) for b in [np.concatenate([ix[k] for k in rng.choice(u, len(u))]) for _ in range(1000)]]
        o = D.groupby("case").apply(lambda g: (-g.rough).rank().corr(g.dice.rank()), include_groups=False)
        out += [f"- roughness alone on the given masks (smoother = better): spot {E.auroc(s, bad):.2f} ({np.nanquantile(bs, .025):.2f} to {np.nanquantile(bs, .975):.2f}), order {o.mean():.2f}",
                f"- given masks: rougher than the median of their volume's masks and in the worst quarter: {((D.rough > D.groupby('case').rough.transform('median')) & bad).sum()} of {bad.sum()} bad", ""]
    txt = "\n".join(out); open(os.path.join(HERE, "report_e29.md"), "w").write(txt); print(txt)
