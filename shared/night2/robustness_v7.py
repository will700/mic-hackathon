# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "scikit-learn", "scikit-image", "tifffile", "imagecodecs"]
# ///
"""AFTER_PRIMARY CPU #2: how the judge v7 candidate's answers move when the image or the masks are disturbed.

Written 17 Dec ~05:10 UK by the Night 2 runner. Measurement only: nothing is chosen or tuned on it. Never opens the lamella holdout.

Lamella, the 132 dev images, the 4 given masks (slots shuffled as in eval_suite.py): corrected mask first (per image and per milling
sequence, 95% interval) and how often the first pick is the same as on the clean image, for each disturbance:
  clean; Gaussian noise 5% and 15% of the image's 1-99 percentile range; Gaussian blur sigma 1 and 2 px; brightness +20% of the range;
  contrast x0.6; 16-bit (the 8-bit image x 257 as uint16); all masks shifted by 4 px (misregistered against the image);
  only one mask shifted by 4 px (that mask should drop).
3D, the 5 labelled vesicle and 2 labelled placenta volumes (placenta at half resolution), all given masks: Spearman of rank against
true Dice, clean and with noise 15% / blur 1.5 voxels.

Usage: shared/overnight/launch -n n2-robust-v7 -m 16 -t 1 -- uv run shared/night2/robustness_v7.py
"""
from __future__ import annotations

import csv
import json
import pathlib
import sys
import time
from collections import defaultdict

import numpy as np
import scipy.ndimage as ndi
import tifffile
from scipy.stats import spearmanr

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import guards  # noqa: E402
import judge_v7_zero_nn as V7  # noqa: E402
from zero_nn_3d import load_3d_cases, read_vol_norm, read_mask_bool  # noqa: E402

OUT_MD = HERE / "out_robustness_v7.md"
OUT_JSON = REPO / "data/_work/night2/robustness_v7.json"


def _range(a):
    lo, hi = np.percentile(a, [1, 99])
    return float(hi - lo) if hi > lo else 1.0


def disturb_img(img, kind, rng):
    a = img.astype(np.float32)
    r = _range(a)
    if kind == "noise5":
        a = a + rng.normal(0, 0.05 * r, a.shape)
    elif kind == "noise15":
        a = a + rng.normal(0, 0.15 * r, a.shape)
    elif kind == "blur1":
        a = ndi.gaussian_filter(a, 1.0)
    elif kind == "blur2":
        a = ndi.gaussian_filter(a, 2.0)
    elif kind == "bright20":
        a = a + 0.2 * r
    elif kind == "contrast06":
        a = (a - a.mean()) * 0.6 + a.mean()
    elif kind == "16bit":
        return (np.clip(img, 0, 255).astype(np.uint16) * 257) if img.dtype == np.uint8 else img
    else:
        return img
    if img.dtype == np.uint8:
        return np.clip(np.round(a), 0, 255).astype(np.uint8)
    return a.astype(img.dtype) if np.issubdtype(img.dtype, np.floating) else np.clip(a, np.iinfo(img.dtype).min, np.iinfo(img.dtype).max).astype(img.dtype)


def shift(m, px=4):
    return np.roll(np.roll(m, px, axis=0), px, axis=1)


LAM_KINDS = ["clean", "noise5", "noise15", "blur1", "blur2", "bright20", "contrast06", "16bit", "shift_all", "shift_one"]


def lamella():
    split = guards.load_lamella_split()
    ids = sorted(split["dev"])
    guards.assert_no_holdout(ids, "robustness_v7")
    seq_of = guards.lamella_seq_map()
    rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/data.csv"))}
    keys = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/key.csv"))}
    first = {k: defaultdict(list) for k in LAM_KINDS}
    same = {k: [] for k in LAM_KINDS}
    shifted_first = []
    for n, iid in enumerate(ids):
        r, kr = rows[iid], keys[iid]
        raw = tifffile.imread(REPO / "data/fibsem" / r["image"])
        slots = ["A", "B", "C", "D"]
        masks = [tifffile.imread(REPO / "data/fibsem" / r[f"label_{s}"]) for s in slots]
        roles = [kr[s] for s in slots]
        perm = np.random.default_rng(int(iid.split("_")[1]) * 7919 + 13).permutation(4)
        m4 = [masks[i] for i in perm]
        ro4 = [roles[i] for i in perm]
        gt = ro4.index("proofread")
        rng = np.random.default_rng(int(iid.split("_")[1]))
        clean_top = None
        for kind in LAM_KINDS:
            img, ms = raw, m4
            if kind == "shift_all":
                ms = [shift(m) for m in m4]
            elif kind == "shift_one":
                ms = [shift(m) if i == gt else m for i, m in enumerate(m4)]
            elif kind != "clean":
                img = disturb_img(raw, kind, rng)
            out = V7.judge_v7_zero_nn(img, ms, object="lamella")
            top = int(np.argmax([m["rank_score"] for m in out["masks"]]))
            if kind == "clean":
                clean_top = top
            first[kind][seq_of[iid]].append(int(top == gt))
            same[kind].append(int(top == clean_top))
            if kind == "shift_one":
                shifted_first.append(int(top == gt))
        if n % 20 == 0:
            print(f"lamella {n}/{len(ids)}", flush=True)
    res = {}
    for kind in LAM_KINDS:
        per_img = float(np.mean([v for vs in first[kind].values() for v in vs]))
        res[kind] = {"first_img": per_img,
                     "first_seq": guards.cluster_bootstrap_ci({s: float(np.mean(v)) for s, v in first[kind].items()}),
                     "same_top_as_clean": float(np.mean(same[kind]))}
    return res


def three_d():
    res = {}
    for ds, down in (("vesicle", 1), ("placenta", 2)):
        cases = load_3d_cases(ds, "labelled")
        out = defaultdict(list)
        for c in cases:
            img = read_vol_norm(c["image"], down=down)
            ms = [read_mask_bool(p, down=down, shape=img.shape) for p in c["cands"]]
            gt = read_mask_bool(c["gt"], down=down, shape=img.shape)
            td = [2 * float((m & gt).sum()) / max(float(m.sum() + gt.sum()), 1.0) for m in ms]
            rng = np.random.default_rng(7)
            for kind in ("clean", "noise15", "blur15"):
                im = img
                if kind == "noise15":
                    im = (img + rng.normal(0, 0.15, img.shape)).astype(np.float32)
                elif kind == "blur15":
                    im = ndi.gaussian_filter(img, 1.5).astype(np.float32)
                o = V7.judge_v7_zero_nn(im, ms, object=ds)
                rk = [m["rank_score"] for m in o["masks"]]
                sp = spearmanr(rk, td).correlation
                out[kind].append(float(sp) if np.isfinite(sp) else 0.0)
        res[ds] = {k: float(np.mean(v)) for k, v in out.items()} | {"n_vols": len(cases)}
        print(ds, res[ds], flush=True)
    return res


def main():
    t0 = time.time()
    lam = lamella()
    d3 = three_d()
    md = ["# Judge v7 candidate under disturbance (measurement only)", "",
          f"_17 Dec, Night 2 runner. `shared/night2/robustness_v7.py`, {time.time() - t0:.0f} s. Lamella: 132 dev images, 4 given masks; "
          "3D: labelled volumes, all given masks._", "",
          "| Lamella disturbance | Corrected first, per image | Per sequence (95%) | Same first pick as clean |", "|---|---:|---:|---:|"]
    for k, v in lam.items():
        c = v["first_seq"]
        md.append(f"| {k} | {100 * v['first_img']:.1f}% | {100 * c['mean']:.1f}% ({100 * c['ci_lo']:.1f}–{100 * c['ci_hi']:.1f}) | {100 * v['same_top_as_clean']:.1f}% |")
    md += ["", "`shift_one` shifts only the corrected mask by 4 px, so a judge that sees the image should stop putting it first.", "",
           "| 3D, Spearman of rank vs true Dice | clean | noise 15% | blur 1.5 |", "|---|---:|---:|---:|"]
    for ds, v in d3.items():
        md.append(f"| {ds} ({v['n_vols']} labelled vols) | {v['clean']:.3f} | {v['noise15']:.3f} | {v['blur15']:.3f} |")
    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({"lamella": lam, "3d": d3}, indent=1))
    print("\n".join(md), flush=True)


if __name__ == "__main__":
    main()
