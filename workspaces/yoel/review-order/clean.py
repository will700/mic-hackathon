# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "pandas"]
# ///
"""Clean questions: each place is one connected patch where the mask says X and another answer says Y, the same X and Y everywhere in it.
Answering "Y" takes exactly those pixels over. Every place gets label-free evidence: how many other masks back Y, and whether the image looks like X or like Y there.
The label is only used for `gain` (wrong pixels removed if the place is changed) and `real`. Needs cache.py.   uv run workspaces/yoel/review-order/clean.py"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd, scipy.ndimage as ndi
R = Path(__file__).resolve().parents[3]; O = R / "data/_work/review_order"
SEQ = {i: c["cluster_id"] for c in json.loads((R / "shared/splits/lamella_split.json").read_text())["clusters"] for i in c["ids"]}
LEAST = 60   # raw pixels

def look(img, m):
    """Log chance of each material at each pixel, learned in this image where all masks agree. Half size, as in the judge's image fit."""
    a = img[..., 0] if img.ndim == 3 else img; a = a.astype(np.float32); lo, hi = np.percentile(a, [1, 99]); a = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
    H, W = a.shape; h, w = H // 2, W // 2; g = a[:h * 2, :w * 2].reshape(h, 2, w, 2).mean((1, 3)); s = m[:, :h * 2:2, :w * 2:2]; ok = (s == s[0]).all(0)
    m1, m3 = ndi.gaussian_filter(g, 1.5), ndi.gaussian_filter(g, 3); sd = np.sqrt(np.maximum(ndi.gaussian_filter(g * g, 3) - m3 * m3, 0))
    F = np.stack([m1, m3, ndi.gaussian_filter(g, 8), np.log(sd + 1e-3)], -1); F = (F - F.mean((0, 1))) / (F.std((0, 1)) + 1e-6); ll = np.full((5, h, w), np.nan, np.float32); rng = np.random.default_rng(0)
    for k in range(5):
        p = np.flatnonzero(ok & (s[0] == k))
        if len(p) < 50: continue
        Z = F.reshape(-1, 4)[rng.choice(p, min(5000, len(p)), replace=False)]; mu = Z.mean(0); C = np.cov(Z.T) + 1e-2 * np.eye(4); d = F - mu
        ll[k] = -.5 * (np.einsum("...i,ij,...j->...", d, np.linalg.inv(C), d) + np.linalg.slogdet(C)[1])
    return g, ok, s[0], ll

def one(f):
    z = np.load(f); m, t, id = z["m"], z["t"], f.stem; g, ok, s0, ll = look(z["img"], m); H, W = t.shape; h, w = g.shape; rows = []
    for i in range(3):
        a = m[i]; o = [m[k] for k in range(3) if k != i]; both = (o[0] == o[1]) & (o[0] != a)
        for votes, y_map, on in ((2, o[0], both), (1, o[0], (o[0] != a) & ~both), (1, o[1], (o[1] != a) & ~both)):
            for x, y in {(int(p), int(q)) for p, q in zip(a[on][::7], y_map[on][::7])}:
                lab, n = ndi.label(on & (a == x) & (y_map == y), np.ones((3, 3)))
                if not n: continue
                size = np.bincount(lab.ravel(), minlength=n + 1); box = ndi.find_objects(lab)
                for k in np.flatnonzero(size >= LEAST):
                    if not k: continue
                    b = box[k - 1]; L = lab[b] == k; T = t[b][L]
                    c = tuple(slice(max(0, q.start // 2 - 20), min(lim, q.stop // 2 + 21)) for q, lim in zip(b, (h, w))); P = lab[:h * 2:2, :w * 2:2][c] == k
                    if not P.any(): P[np.unravel_index(np.abs(np.add.outer(np.arange(P.shape[0]) - P.shape[0] // 2, np.arange(P.shape[1]) - P.shape[1] // 2)).argmin(), P.shape)] = True
                    near = ok[c] & (ndi.distance_transform_edt(~P) < 20); v = g[c][P].mean(); side = [g[c][near & (s0[c] == q)] for q in (x, y)]
                    dist = [abs(v - q.mean()) / (g[c][near].std() + 1e-3) if len(q) > 20 else np.nan for q in side]
                    r = ll[y][c][P] - ll[x][c][P]
                    rows.append(dict(case=id, seq=SEQ[id], mask=i, best=i == int(z["best"]), verdict=str(z["verdict"]), x=x, y=y, votes=votes, size=int(size[k]), thick=float(ndi.distance_transform_edt(np.pad(L, 1)).max()),
                                     image=float(np.clip(np.nanmean(r), -20, 20)) if np.isfinite(r).any() else 0., near=float(dist[0] - dist[1]) if np.isfinite(dist).all() else 0., gain=int((T == y).sum()) - int((T == x).sum()), right=float((T == y).mean()),
                                     cy=(b[0].start + b[0].stop) / 2 / H, cx=(b[1].start + b[1].stop) / 2 / W, y0=b[0].start, y1=b[0].stop, x0=b[1].start, x1=b[1].stop, k=int(k), wrong=int((a != t).sum()), pixels=a.size))
    return rows

if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 5) as ex: d = pd.DataFrame([r for q in ex.map(one, sorted((O / "cache").glob("*.npz"))) for r in q])
    d["real"] = d.gain > 0; d.to_csv(O / "clean.csv", index=False, float_format="%.5g"); print(len(d), "places on 396 masks;", d.best.sum(), "on the best masks;", (d.best & (d.verdict == "review")).sum(), "in Review")
