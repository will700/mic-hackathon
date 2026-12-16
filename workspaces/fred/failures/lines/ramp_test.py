"""Fred's idea (16 Dec, evening): does each border sit on the brightness ramp? Look half only.

For every border pixel of a mask, take the normal to the border (from the smoothed mask), sample the lightly smoothed image along it from
-R to +R px, and find where brightness changes fastest. The offset is the distance from the border to that point. A mask whose borders sit on
the ramp has small offsets. More local than lines_test.py, which correlated whole blurred borders.

Half resolution, like the judge. Only border points within 3 px of a place where the four masks differ count (elsewhere all four borders are
the same). A mask with no border there gets offset R (as if far off). Score = minus the offset, so higher is better. Uses no answer.
List fixed before any score was seen:
  R5 mean, R5 median, R5 seen      R = 5 px at half size (10 px full size); "seen" = mean weighted by edge strength / a clear border's, at most 1
  R10 mean, R10 median, R10 seen   the same with R = 10 px
  R5 mean whole                    R = 5, mean over the whole border, not only near disputed places
Each alone, as the average rank with version 5, and as a re-pick between version 5's top two; each with and without the one piece rule.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import ndimage as ndi
from scipy.stats import rankdata
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import viewer as v
import seeds as Q
J = Q.J
LOOK = [i for n, i in enumerate(v.DEV) if v.IS_LOOK[n]]
STEP = 0.5


def border(m):
    """Pixels with a 4-neighbour of another class (no wrap-around)."""
    e = np.zeros(m.shape, bool)
    e[1:] |= m[1:] != m[:-1]; e[:-1] |= m[:-1] != m[1:]
    e[:, 1:] |= m[:, 1:] != m[:, :-1]; e[:, :-1] |= m[:, :-1] != m[:, 1:]
    return e


def offsets(img_s, m, R, keep):
    """Offset to the steepest brightness change and its strength, for border pixels of m inside keep."""
    e = border(m) & keep
    ys, xs = np.nonzero(e)
    off, strength = np.empty(len(ys)), np.empty(len(ys))
    t = np.arange(-R, R + STEP / 2, STEP)
    for k in np.unique(m[ys, xs]):
        sel = m[ys, xs] == k
        ind = ndi.gaussian_filter((m == k).astype(float), 2)
        gy, gx = ndi.sobel(ind, 0), ndi.sobel(ind, 1)
        ny, nx = -gy[ys[sel], xs[sel]], -gx[ys[sel], xs[sel]]          # outward normal of class k
        n = np.hypot(ny, nx) + 1e-12
        ny, nx = ny / n, nx / n
        cy, cx = ys[sel] + 0.5 * ny, xs[sel] + 0.5 * nx                 # the border lies half a pixel outside the pixel
        py = cy[:, None] + t[None] * ny[:, None]
        px = cx[:, None] + t[None] * nx[:, None]
        prof = ndi.map_coordinates(img_s, [py.ravel(), px.ravel()], order=1, mode="nearest").reshape(py.shape)
        d = np.abs(np.gradient(prof, STEP, axis=1))
        j = d.argmax(1)
        off[sel], strength[sel] = np.abs(t[j]), d[np.arange(len(j)), j]
    return off, strength


def measure(i):
    img = J._prep_image(v.read(v.rows[i]["image"]), 2)
    names = [v.key[i][s] for s in Q.slots(i)]
    ms = [J._prep_mask(v.read(v.rows[i][f"label_{s}"]), 2, False) for s in Q.slots(i)]
    img_s = ndi.gaussian_filter(img.astype(float), 1)
    L = np.stack(ms)
    near = ndi.binary_dilation((L != L[0]).any(0), iterations=3)
    whole = np.ones(img.shape, bool)
    g = ndi.gaussian_gradient_magnitude(img_s, 1.0)
    sure = np.all([border(m) for m in ms], axis=0)
    ref = np.percentile(g[sure], 90) if sure.sum() > 50 else np.percentile(g, 99)
    rec = []
    for a, k in enumerate(names):
        r = dict(image=i, mask=k)
        for R in (5, 10):
            o, s = offsets(img_s, ms[a], R, near)
            if len(o) == 0:
                r[f"R{R} mean"] = r[f"R{R} median"] = r[f"R{R} seen"] = -R
            else:
                w = np.clip(s / ref, 0, 1) + 1e-9
                r[f"R{R} mean"], r[f"R{R} median"], r[f"R{R} seen"] = -o.mean(), -np.median(o), -(o * w).sum() / w.sum()
            r[f"R{R} points"] = len(o)
        o, _ = offsets(img_s, ms[a], 5, whole)
        r["R5 mean whole"] = -o.mean() if len(o) else -5
        rec.append(r)
    return rec


VERSIONS = ["R5 mean", "R5 median", "R5 seen", "R10 mean", "R10 median", "R10 seen", "R5 mean whole"]

if __name__ == "__main__":
    out_csv = Path(__file__).with_name("ramp_scores_look.csv")
    if out_csv.exists() and "--again" not in sys.argv:
        t = pd.read_csv(out_csv)
    else:
        with ProcessPoolExecutor(4) as p:
            t = pd.DataFrame([r for x in p.map(measure, LOOK) for r in x])
        t.to_csv(out_csv, index=False)
    seq = np.array([v.SEQ[i] for i in LOOK]); b16 = np.array([v.BITS[s] == 16 for s in seq])
    v5 = v.MEASURES[v.JUDGE][v.IS_LOOK]
    bad = v.MEASURES["lamella in one piece"][v.IS_LOOK] < 0
    bad[bad.all(1)] = False
    piece = lambda s: np.where(bad, -np.inf, s)
    rk = lambda s: rankdata(s, axis=1)
    fair = lambda c: pd.Series(c).groupby(seq).mean().mean()

    def first(s):
        top = s == s.max(1, keepdims=True)
        return top[:, 0] / top.sum(1)

    base = {False: first(v5), True: first(piece(v5))}
    rows = [dict(check="version 5", how="-", one_piece=r, right=base[r].sum(), per_seq=fair(base[r]), r16=base[r][b16].sum(), fixed="", broken="") for r in (False, True)]
    for n in VERSIONS:
        s = t.pivot(index="image", columns="mask", values=n).loc[LOOK, v.MAKERS].to_numpy()
        for how, x in (("alone", s), ("avg rank with v5", (rk(s) + rk(v5)) / 2), ("re-pick v5 top two", np.where(rk(-v5) <= 2, s, -np.inf))):
            for r in (False, True):
                c = first(piece(x) if r else x)
                f, b = np.flatnonzero(c > base[r]), np.flatnonzero(c < base[r])
                rows.append(dict(check=n, how=how, one_piece=r, right=c.sum(), per_seq=fair(c), r16=c[b16].sum(),
                                 fixed=" ".join(f"{LOOK[j][4:]}/{seq[j]}" for j in f), broken=" ".join(f"{LOOK[j][4:]}/{seq[j]}" for j in b)))
    pd.set_option("display.width", 320, "display.max_colwidth", 120)
    print(f"look half: n = {len(LOOK)} images, {len(set(seq))} sequences, {b16.sum()} at 16 bit")
    print(pd.DataFrame(rows).round(3).to_string(index=False))
    s = t.pivot(index="image", columns="mask", values="R5 mean").loc[LOOK, v.MAKERS]
    print("\nproofread has the smallest offset (R5 mean, ties shared):", round(first(s.to_numpy()).sum(), 1), "of", len(LOOK))
    print("first by R5 mean, per maker:", s.idxmax(axis=1).value_counts().to_dict())
    print("\nimg_0121 (offsets in half-size px):")
    print(t[t.image == "img_0121"].set_index("mask").loc[v.MAKERS, VERSIONS + ["R5 points", "R10 points"]].round(3).T.to_string())
