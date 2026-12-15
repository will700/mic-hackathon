"""Does working at half resolution change which mask image fit picks?

Run:  python resolution_test.py        (a few minutes; reads images straight from data/fibsem/data.zip)

Will's image-fit checks shrink each 1536 x 1024 image to 768 x 512 first. Here we run the same two checks at
both sizes on 20 dev images, each from a different milling sequence, and ask: does the chosen mask change?

One catch: the checks learn each class from 4,000 RANDOM pixels, so the choice can change a little even at the
same size. We therefore repeat every run with 5 random seeds. Resolution only matters if it changes the choice
MORE than simply changing the seed does.
"""
import csv
import io
import itertools
import json
import subprocess
import sys
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import tifffile
from scipy import ndimage as ndi
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "workspaces/will/sweep-lamella"))
import signals as S                         # Will's own code for the checks

N_IMAGES, SEEDS = 20, range(5)
git = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=ROOT,
                     capture_output=True, text=True, check=True).stdout.strip()
DATA = Path(git).parent / "data/fibsem"     # data/ lives in the main checkout
ZIP = zipfile.ZipFile(DATA / "data.zip")
rows = {r["image_id"]: r for r in csv.DictReader(open(DATA / "data.csv"))}
split = json.load(open(ROOT / "shared/splits/lamella_split.json"))
dev = set(split["dev"])                     # the 37 holdout images are never opened
saved = json.load(open(ROOT / "workspaces/will/sweep-lamella/scores.json"))


def read(path):
    return tifffile.imread(io.BytesIO(ZIP.read(path)))


def prepare(image, labels, size):
    """Make what Will's checks need. size = 1 for half resolution (his version), 2 for full resolution.

    Every blur is twice as wide in pixels at full resolution, so it covers the same real distance.
    The three features are copied from features() in workspaces/will/fft-texture/lamella_fft.py."""
    a = image.astype(np.float32)
    lo, hi = np.percentile(a, [1, 99])
    a = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
    if size == 1:
        a = a.reshape(512, 2, 768, 2).mean((1, 3))
        labels = labels[:, ::2, ::2]
    mean = ndi.gaussian_filter(a, 3 * size)
    sd = np.sqrt(np.maximum(ndi.gaussian_filter(a * a, 3 * size) - mean * mean, 0))
    F = np.stack([mean, ndi.gaussian_filter(a, 8 * size), np.log(sd + 1e-3)], -1).reshape(-1, 3)
    F = (F - F.mean(0)) / (F.std(0) + 1e-6)
    # Will's code looks for these features in columns 16 to 18, so put 16 empty columns in front
    X = np.concatenate([np.zeros((len(F), 16), np.float32), F.astype(np.float32)], 1)
    return dict(X=X, L=labels.reshape(4, -1).T)


def two_checks(d, size, seed):
    """Will's fit_intensity3 and energy_l1.

    energy_l1 = (image fit added up over pixels) - 1 x (number of border pixels). Doubling the resolution gives
    4 times the pixels but only about 2 times the border, so a penalty of 2 keeps the same balance."""
    S.H, S.W = 512 * size, 768 * size
    out = {}
    for name, f in (("fit_intensity3", S.fit_intensity3), ("energy_l1", lambda d: S._energy(d, float(size)))):
        S._gauss_fit.__defaults__ = (4000, np.random.default_rng(seed), 1e-3)      # fresh random pixels
        out[name] = np.array(f(d), float)
    return out


def gap(s):
    """How clear the winner is: (best - second) / (best - worst). 0 = a tie, 1 = the other three are level."""
    a = np.sort(s)
    return (a[3] - a[2]) / (a[3] - a[0]) if a[3] > a[0] else 0.0


# One random dev image from each of 20 randomly chosen milling sequences
rng = np.random.default_rng(0)
sequences = [[i for i in c["ids"] if i in dev] for c in split["clusters"]]
sequences = [s for s in sequences if s]
chosen = sorted(str(rng.choice(sequences[k])) for k in rng.permutation(len(sequences))[:N_IMAGES])
print(f"{len(chosen)} images from {len(sequences)} dev sequences: {', '.join(chosen)}")

records = []
for image_id in chosen:
    assert image_id in dev
    r = rows[image_id]
    image = read(r["image"])
    image = image[..., 0] if image.ndim == 3 else image
    order = np.random.default_rng(int(image_id[4:]) * 7919 + 13).permutation(4)    # Will's shuffle of the 4 masks
    labels = np.stack([read(r[f"label_{s}"]) for s in "ABCD"])[order].astype(np.uint8)
    rec = dict(image=image_id, bits=image.dtype.itemsize * 8)

    # Cracks (class 3): how big, how thin, and how much lies in parts only 1 or 2 pixels wide at half resolution
    crack = labels == 3
    rec["crack_pixels"] = crack.sum((1, 2)).mean()
    widths = [2 * ndi.distance_transform_edt(c)[c].mean() for c in crack if c.any()]
    rec["crack_thickness"] = np.mean(widths) if widths else np.nan
    rec["disputed_pixels"] = int((labels != labels[0]).any(0).sum())

    scores = {}
    for size, name in ((1, "half"), (2, "full")):
        t = time.time()
        d = prepare(image, labels, size)
        runs = [two_checks(d, size, seed) for seed in SEEDS]
        rec[f"seconds_{name}"] = (time.time() - t) / len(SEEDS)
        for check in ("fit_intensity3", "energy_l1"):
            scores[check, name] = np.array([x[check] for x in runs])              # seeds x 4 masks
    for check in ("fit_intensity3", "energy_l1"):
        half, full = scores[check, "half"], scores[check, "full"]
        ph, pf = half.argmax(1), full.argmax(1)
        pairs = list(itertools.combinations(SEEDS, 2))
        rec[f"{check}_seed_change_half"] = np.mean([ph[a] != ph[b] for a, b in pairs])
        rec[f"{check}_seed_change_full"] = np.mean([pf[a] != pf[b] for a, b in pairs])
        rec[f"{check}_resolution_change"] = np.mean([a != b for a in ph for b in pf])
        # the usual pick = the winner of the scores averaged over the 5 seeds
        rec[f"{check}_pick_half"], rec[f"{check}_pick_full"] = int(half.mean(0).argmax()) + 1, int(full.mean(0).argmax()) + 1
        rec[f"{check}_gap_half"], rec[f"{check}_gap_full"] = gap(half.mean(0)), gap(full.mean(0))
        rec[f"{check}_rank_agreement"] = spearmanr(half.mean(0), full.mean(0)).statistic
        rec[f"{check}_will_pick"] = int(np.argmax(saved[check][image_id])) + 1
        for m in range(4):
            rec[f"{check}_half_{m + 1}"], rec[f"{check}_full_{m + 1}"] = half.mean(0)[m], full.mean(0)[m]
    records.append(rec)
    print(f"   {image_id}  half {rec['seconds_half']:.1f} s, full {rec['seconds_full']:.1f} s per run  "
          f"energy_l1 picks mask {rec['energy_l1_pick_half']} -> {rec['energy_l1_pick_full']}", flush=True)

t = pd.DataFrame(records)
t.to_csv(HERE / "resolution_test.csv", index=False, float_format="%.6g")
print(f"\nTime per run of both checks: half {t['seconds_half'].mean():.1f} s, full {t['seconds_full'].mean():.1f} s per image")
for check in ("fit_intensity3", "energy_l1"):
    changed = t[f"{check}_pick_half"] != t[f"{check}_pick_full"]
    print(f"\n{check}")
    print(f"   our half-resolution pick matches Will's saved pick in {(t[f'{check}_pick_half'] == t[f'{check}_will_pick']).sum()} of {len(t)}")
    print(f"   the pick changes between half and full resolution in {changed.sum()} of {len(t)}: {', '.join(t.loc[changed, 'image']) or 'none'}")
    print(f"   chance of a different pick: new seed, half {t[f'{check}_seed_change_half'].mean():.1%}; new seed, full {t[f'{check}_seed_change_full'].mean():.1%};"
          f" new resolution {t[f'{check}_resolution_change'].mean():.1%}")
    g, h = t[f"{check}_gap_half"], t[f"{check}_gap_full"]
    print(f"   gap between best and second (0 to 1): median {g.median():.2f} at half, {h.median():.2f} at full; median change {(h - g).median():+.3f},"
          f" bigger at full in {(h > g).sum()} of {len(t)}, typical size of change {(h - g).abs().median():.3f}")
    print(f"   order of the 4 masks: mean rank correlation {t[f'{check}_rank_agreement'].mean():.2f}, identical in {(t[f'{check}_rank_agreement'] > 0.999).sum()} of {len(t)}")
    if changed.any():
        print(f"   gap at half resolution: {g[changed].median():.2f} where the pick changed, {g[~changed].median():.2f} where it didn't")
        for c in ("crack_pixels", "crack_thickness", "disputed_pixels"):
            print(f"   {c:16s} median {t.loc[changed, c].median():.4g} where the pick changed, {t.loc[~changed, c].median():.4g} where it didn't")
    for c in ("crack_pixels", "crack_thickness"):
        ok = t[c].notna()
        print(f"   {c} against size of gap change: rank correlation {spearmanr(t.loc[ok, c], (h - g).abs()[ok]).statistic:+.2f} ({ok.sum()} images)")
print("\nImages with no cracks in any mask:", int((t["crack_pixels"] == 0).sum()))
print("\nSaved resolution_test.csv")
