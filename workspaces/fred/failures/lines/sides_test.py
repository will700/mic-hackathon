"""Fred's idea, second form (16 Dec): where the image edge is faint, a side border should carry on the line it has where the edge is clear. Look half only.

Side border of a mask: in each row, the left and right end of everything that is not background (biggest piece).
Image edge: the strongest sideways brightness change within 15 px of the four masks' median border. Clear rows: at least half of that side's 90th percentile.
Line: straight, robust fit through the clear rows. whole = one line per side. local = fitted to the 150 nearest clear rows.
List fixed before any score was seen (higher = better):
  whole/local, faint/all/Pt   minus the mean distance (px, at most 30) of the border from the line: on faint rows, all rows, or rows with Pt at that side
  own, all/Pt                 no image: minus how much the mask's own side border bends (distance from its middle over 60 rows)
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import viewer as v
LOOK = [i for n, i in enumerate(v.DEV) if v.IS_LOOK[n]]


def ends(l):
    """row -> first and last column of the biggest piece that is not background (nan if none, or if it touches the picture's side)."""
    lab, n = ndi.label(l > 0)
    out = np.full((2, l.shape[0]), np.nan)
    if n:
        b = lab == 1 + np.argmax(np.bincount(lab.ravel())[1:])
        ok = b.any(1)
        out[0, ok], out[1, ok] = b.argmax(1)[ok], l.shape[1] - 1 - b[:, ::-1].argmax(1)[ok]
    out[(out < 3) | (out > l.shape[1] - 4)] = np.nan
    return out


def robust(y, x, w=None):
    """Straight line by reweighted least squares (Tukey)."""
    w = np.ones(len(y))
    for _ in range(15):
        c = np.polyfit(y - y.mean(), x, 1, w=np.sqrt(w) + 1e-6)
        r = x - np.polyval(c, y - y.mean())
        s = max(1.4826 * np.median(np.abs(r)), 0.5)
        w = np.clip(1 - (r / (4.7 * s)) ** 2, 0, None) ** 2
    return lambda q: np.polyval(c, q - y.mean())


def sides(i):
    """For each side: rows, the four borders, clear rows, the two lines, rows with Pt there."""
    img, m = v.load(i)
    g = np.abs(ndi.gaussian_filter(img.astype(np.float32), (6, 2), order=(0, 1)))
    E, out = {k: ends(m[k]) for k in v.MAKERS}, []
    for side in (0, 1):
        x = np.array([E[k][side] for k in v.MAKERS])
        rows = np.nonzero(np.isfinite(x).all(0))[0]
        if len(rows) < 100:
            continue
        x, mid = x[:, rows], np.median(x[:, rows], axis=0)
        cols = np.clip(mid[:, None].astype(int) + np.arange(-15, 16), 0, img.shape[1] - 1)
        near = g[rows[:, None], cols]
        peak, strong = cols[np.arange(len(rows)), near.argmax(1)], near.max(1)
        clear = strong >= np.percentile(strong, 90) / 2
        if clear.sum() < 60:
            continue
        cy, cx = rows[clear].astype(float), peak[clear].astype(float)
        whole = robust(cy, cx)(rows.astype(float))
        local = np.zeros(len(rows))
        for a in range(0, len(rows), 10):
            near_rows = np.argsort(np.abs(cy - rows[a]))[:150]
            local[a:a + 10] = robust(cy[near_rows], cx[near_rows])(rows[a:a + 10].astype(float))
        pt = np.mean([[(m[k][r, max(int(b) - 6, 0):int(b) + 7] == 1).any() for r, b in zip(rows, mid)] for k in v.MAKERS], axis=0) >= .5
        out.append(dict(side=side, rows=rows, x=x, clear=clear, whole=whole, local=local, pt=pt))
    return out


def measure(i):
    S, rec = sides(i), []
    for n, k in enumerate(v.MAKERS):
        r = dict(image=i, mask=k)
        for name in ("whole", "local"):
            d = [(np.minimum(np.abs(s["x"][n] - s[name]), 30), s) for s in S]
            for part, pick in (("faint", lambda s: ~s["clear"]), ("all", lambda s: s["pt"] | True), ("Pt", lambda s: s["pt"])):
                q = np.concatenate([a[pick(s)] for a, s in d]) if d else np.array([])
                r[f"{name}, {part}"] = -q.mean() if len(q) else 0.0
        b = [(np.minimum(np.abs(s["x"][n] - ndi.uniform_filter1d(s["x"][n], 61, mode="nearest")), 30), s) for s in S]
        for part, pick in (("all", lambda s: s["pt"] | True), ("Pt", lambda s: s["pt"])):
            q = np.concatenate([a[pick(s)] for a, s in b]) if b else np.array([])
            r[f"own, {part}"] = -q.mean() if len(q) else 0.0
        rec.append(r)
    return rec


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as p:
        t = pd.DataFrame([r for x in p.map(measure, LOOK) for r in x])
    t.to_csv("sides_scores_look.csv", index=False)
    print(len(t), "rows; images with no usable side or rows per check:", {c: int((t.groupby("image")[c].apply(lambda s: (s == 0).all())).sum()) for c in t.columns[2:]})
