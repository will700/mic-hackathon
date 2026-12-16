# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas", "scikit-image"]
# ///
"""E6c: where to look with ONE given lamella model mask. Map = where the mask differs from the per-pixel majority of our 8 fold models (trained on the
corrected masks of the other folds). As E6: 32x32 blocks (half-size image) holding a border of the mask or of the reference are reviewed in order; share of the
mask's wrong pixels (against the corrected mask) found when 5, 10, 20% of the image has been looked at. Orders: reference, several masks (where the mask
differs from the other two given models; they agree with each other there), random among candidate blocks. 132 dev images x 3 given models; sequences count once.

usage: uv run maps_lamella.py     -> e6/report_e6lam.md
"""
import json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../e1"))
from sam_checks import lamella, REPO  # noqa: E402
sys.path.insert(0, os.path.join(REPO, "workspaces/will/overnight")); import techniques as T  # noqa: E402  (the judge's one-mask map: self-fit)
SP = json.load(open(f"{REPO}/shared/splits/lamella_split.json")); DEV = sorted(SP["dev"]); CL = {i: c["cluster_id"] for c in SP["clusters"] for i in c["ids"]}
B = 32


def border(m):
    b = np.zeros(m.shape, bool); d0 = m[1:] != m[:-1]; d1 = m[:, 1:] != m[:, :-1]
    b[1:] |= d0; b[:-1] |= d0; b[:, 1:] |= d1; b[:, :-1] |= d1; return b


def blocks(a):
    h, w = a.shape; return a[: h - h % B, : w - w % B].reshape(h // B, B, w // B, B).sum((1, 3)).ravel()


def run(i):
    img, masks = lamella(i); M = {s: m[0] for k, (s, m) in masks.items()}
    own = np.stack([m[0] for k, (s, m) in masks.items() if s == "track1"]); ref = np.stack([(own == v).sum(0) for v in range(5)]).argmax(0)
    truth = M["proofread"]; rng = np.random.default_rng(int(i[4:])); rows = []; ctx = T.features(img[0], (1, 1))
    for s in ("model_1", "model_2", "model_3"):
        m = M[s]; wrong = blocks(m != truth); tot = wrong.sum()
        if tot == 0: continue
        oth = [M[o] for o in ("model_1", "model_2", "model_3") if o != s]
        cand = blocks(border(m) | border(ref)) > 0; n_all = len(wrong)
        orders = {"reference": blocks(m != ref), "several_masks": blocks((m != oth[0]) & (oth[0] == oth[1])) + 0.5 * blocks(m != oth[0]), "random": rng.random(n_all)}
        fs = T.fit_self(img[0], m, ctx, rng=np.random.default_rng(0)); orders["judge_self_fit_map"] = blocks(fs["map"]) if fs and fs.get("map") is not None else rng.random(n_all)
        r = dict(image=i, seq=CL[i], mask=s)
        for n, sc in orders.items():
            idx = np.flatnonzero(cand); idx = idx[np.argsort(-sc[idx], kind="stable")]; cum = np.cumsum(wrong[idx]) / tot; area = np.arange(1, len(idx) + 1) / n_all
            for f in (0.05, 0.10, 0.20):
                j = np.searchsorted(area, f, side="right") - 1; r[f"{n}_{int(f * 100)}"] = float(cum[j]) if j >= 0 else 0.0
        rows.append(r)
    return rows


if __name__ == "__main__":
    with Pool(16) as p: R = pd.DataFrame([r for rs in p.map(run, DEV) for r in rs])
    S = R.drop(columns=["image", "mask"]).groupby("seq").mean(); rng = np.random.default_rng(0)
    out = [f"# E6c: where to look with one given lamella model mask ({len(R)} masks, {len(S)} sequences; share of its wrong pixels found)", "", "| order | 5% | 10% | 20% |", "|---|---|---|---|"]
    for n in ("reference", "judge_self_fit_map", "several_masks", "random"):
        cells = []
        for f in (5, 10, 20):
            v = S[f"{n}_{f}"].to_numpy(); b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(1000)]
            cells.append(f"{v.mean():.0%} ({np.quantile(b, .025):.0%} to {np.quantile(b, .975):.0%})")
        out.append(f"| {n} | " + " | ".join(cells) + " |")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e6lam.md"), "w").write(txt); print(txt)
