# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow", "scipy"]
# ///
"""Build the deterministic, group-stratified dev / holdout split for Lamella (FIB-SEM).

Uses ONLY the raw image thumbnails and image metadata (bit depth, pixel size) — never reads
`key.csv` or `truth` — so zero label information leaks into split construction.

Why group-stratified?
Pairwise Pearson correlation on 64x48 grayscale thumbnails reveals that the 169 lamella images
are shuffled frames from ~57 distinct milling sequences (at r >= 0.85, connected components have
zero mixed bit depths and zero mixed pixel sizes; median nearest-neighbor correlation is 0.996).
Splitting randomly by image would leak near-identical frames (r > 0.99) across dev and holdout.
"""
from __future__ import annotations

import json
import pathlib
import random
import numpy as np
from PIL import Image
from scipy.sparse.csgraph import connected_components

ROOT = pathlib.Path(__file__).resolve().parents[2]
INDEX_PATH = ROOT / "data" / "_web" / "fibsem" / "index.json"
OUT_PATH = pathlib.Path(__file__).resolve().parent / "lamella_split.json"

CORR_THRESHOLD = 0.85
HOLDOUT_FRACTION = 0.30
N_FOLDS = 5
# c03 is 15 near-identical frames; in the holdout it would be 29% of it, so it stays in dev.
KEEP_IN_DEV = {"c03"}
SEED = 20261215


def build_clusters(cases: list[dict]) -> list[dict]:
    vecs = []
    for c in cases:
        im = Image.open(INDEX_PATH.parent / c["thumb"]).convert("L").resize((64, 48))
        v = np.asarray(im, dtype=np.float32).ravel()
        vecs.append((v - v.mean()) / (v.std() + 1e-6))
    X = np.stack(vecs)
    S = (X @ X.T) / X.shape[1]

    n_comp, labels = connected_components(S >= CORR_THRESHOLD, directed=False)
    clusters = []
    for k in range(n_comp):
        members = sorted(
            [cases[i] for i in range(len(cases)) if labels[i] == k],
            key=lambda x: x["id"],
        )
        bits = sorted({m["bits"] for m in members})
        pxs = sorted({round(m["px_nm"], 2) for m in members if m.get("px_nm")})
        assert len(bits) == 1, f"Mixed bit depths in cluster: {bits}"
        assert len(pxs) == 1, f"Mixed pixel sizes in cluster: {pxs}"
        clusters.append(
            {
                "bits": bits[0],
                "px_nm": pxs[0],
                "size": len(members),
                "ids": [m["id"] for m in members],
            }
        )

    clusters.sort(key=lambda c: c["ids"][0])
    for i, c in enumerate(clusters):
        c["cluster_id"] = f"c{i:02d}"
    return clusters


def split_stratum(cs: list[dict], target: int, seed: int) -> tuple[list[dict], list[dict]]:
    """Partition clusters into (holdout, dev) close to `target` images AND ~30% of clusters,
    so holdout has the same cluster-size distribution and pixel-size diversity as dev."""
    target_clusters = max(1, round(HOLDOUT_FRACTION * len(cs)))
    best = None
    for trial in range(4000):
        r = random.Random(seed + trial)
        order = cs[:]
        r.shuffle(order)
        h, d = [], []
        hs = 0
        for c in order:
            if hs + c["size"] <= target + 1:
                h.append(c)
                hs += c["size"]
            else:
                d.append(c)
        size_err = abs(hs - target)
        cluster_err = abs(len(h) - target_clusters)
        n_px = len({c["px_nm"] for c in h})
        score = (size_err, cluster_err, -n_px)
        if best is None or score < best[0]:
            best = (score, h, d)
    _, h, d = best
    return h, d


def main() -> None:
    with open(INDEX_PATH) as f:
        cases = json.load(f)["cases"]

    clusters = build_clusters(cases)
    dev_clusters: list[dict] = []
    holdout_clusters: list[dict] = []

    for bits in (8, 16):
        cs = [c for c in clusters if c["bits"] == bits]
        total = sum(c["size"] for c in cs)
        target = round(HOLDOUT_FRACTION * total)
        h, d = split_stratum(cs, target, SEED + bits * 10000)
        holdout_clusters.extend(c for c in h if c["cluster_id"] not in KEEP_IN_DEV)
        dev_clusters.extend(d + [c for c in h if c["cluster_id"] in KEEP_IN_DEV])

    dev_ids = sorted(i for c in dev_clusters for i in c["ids"])
    holdout_ids = sorted(i for c in holdout_clusters for i in c["ids"])
    assert set(dev_ids).isdisjoint(set(holdout_ids))
    assert len(dev_ids) + len(holdout_ids) == len(cases)

    # 5 balanced group-stratified CV folds inside dev
    folds: list[list[str]] = [[] for _ in range(N_FOLDS)]
    fold_counts = [0] * N_FOLDS
    fold_16 = [0] * N_FOLDS
    for bits in (16, 8):
        cs = sorted(
            [c for c in dev_clusters if c["bits"] == bits],
            key=lambda c: (-c["size"], c["cluster_id"]),
        )
        for c in cs:
            if bits == 16:
                fidx = min(range(N_FOLDS), key=lambda i: (fold_16[i], fold_counts[i]))
            else:
                fidx = min(range(N_FOLDS), key=lambda i: fold_counts[i])
            folds[fidx].extend(c["ids"])
            fold_counts[fidx] += c["size"]
            if bits == 16:
                fold_16[fidx] += c["size"]
    folds = [sorted(f) for f in folds]

    by_id = {c["id"]: c for c in cases}
    out = {
        "policy": (
            "Experiment on `dev` (`dev_folds` gives 5 grouped CV folds). Keep `holdout` for a "
            "final check the team agrees on: no tuning or model selection on it before then."
        ),
        "method": {
            "clustering": f"Connected components of 64x48 grayscale thumbnail Pearson r >= {CORR_THRESHOLD}",
            "stratification": "bit depth (8-bit vs 16-bit) and pixel-size diversity, keeping clusters intact",
            "seed": SEED,
            "uses_labels": False,
        },
        "summary": {
            "total": len(cases),
            "n_clusters": len(clusters),
            "dev": {
                "n_images": len(dev_ids),
                "n_clusters": len(dev_clusters),
                "n_8bit": sum(by_id[i]["bits"] == 8 for i in dev_ids),
                "n_16bit": sum(by_id[i]["bits"] == 16 for i in dev_ids),
                "fold_sizes": [len(f) for f in folds],
                "fold_16bit": fold_16,
            },
            "holdout": {
                "n_images": len(holdout_ids),
                "n_clusters": len(holdout_clusters),
                "n_8bit": sum(by_id[i]["bits"] == 8 for i in holdout_ids),
                "n_16bit": sum(by_id[i]["bits"] == 16 for i in holdout_ids),
            },
        },
        "dev": dev_ids,
        "holdout": holdout_ids,
        "dev_folds": {f"fold_{i}": f for i, f in enumerate(folds)},
        "clusters": clusters,
    }

    OUT_PATH.write_text(json.dumps(out, indent=2) + "\n")
    print(f"Wrote {OUT_PATH}")
    print(json.dumps(out["summary"], indent=2))


if __name__ == "__main__":
    main()
