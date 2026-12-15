"""Grade each lamella mask ON ITS OWN, with and without levelling the image first (Fred's idea).

Run:  python standalone.py        (a few minutes; reads images straight from data/fibsem/data.zip)

No grade ever looks at the other three masks. The answers (key.csv) are only used at the very end, to see how we did.

Three grades, higher = better:
  1. self fit   Learn what each material looks like from this mask's own labels, then ask how well every pixel fits
                the label it was given.
  2. edges      Do the mask's borders sit on real edges in the picture?
  3. physics    Is the lamella one piece? Is platinum (Pt) on one side of it only? Is there no vacuum trapped inside it?

Five versions of the image go into grades 1 and 2:
  none            the image as it is
  plane 1, 2      take away a smooth slope (1 = tilted plane, 2 = gently curved surface)
  blur subtract   take away a very blurred copy of the image
  blur divide     divide by a very blurred copy ("flat field")

Why not just fit a plane to the whole image? The materials really are different: vacuum is dark and the bulk is
bright. A plain plane would tilt to follow where each material sits and "correct" contrast that is real. So we fit
one average brightness PER CLASS plus ONE shared slope, all together. Only the slope is then taken away. The classes
come from the mask being graded, so this stays a one-mask method. Pixels near borders are left out of the fit.
"""
import csv
import io
import json
import subprocess
import sys
import time
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import tifffile
from scipy import ndimage as ndi
from scipy.stats import rankdata, spearmanr

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "workspaces/will/sweep-lamella"))
import signals as S                                     # Will's code: _gauss_fit and _gauss_lp

git = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=ROOT,
                     capture_output=True, text=True, check=True).stdout.strip()
DATA = Path(git).parent / "data/fibsem"
ZIP = zipfile.ZipFile(DATA / "data.zip")
rows = {r["image_id"]: r for r in csv.DictReader(open(DATA / "data.csv"))}
split = json.load(open(ROOT / "shared/splits/lamella_split.json"))
DEV = sorted(split["dev"])                              # the 37 holdout images are never opened
SEQ = {i: c["cluster_id"] for c in split["clusters"] for i in c["ids"]}
H, W = 512, 768                                         # half resolution, as in Will's checks
BACKGROUND, PT, LAMELLA, CRACK, VACUUM = range(5)
VERSIONS = ["none", "plane 1", "plane 2", "blur subtract", "blur divide"]
GRADES = ["self_fit", "self_fit_by_class", "edges", "physics"]


def read(path):
    a = tifffile.imread(io.BytesIO(ZIP.read(path)))
    return a[..., 0] if a.ndim == 3 else a


def load_image(i):
    a = read(rows[i]["image"]).astype(np.float32)
    lo, hi = np.percentile(a, [1, 99])
    return np.clip((a - lo) / (hi - lo + 1e-9), 0, 1).reshape(H, 2, W, 2).mean((1, 3))


# ---------- Levelling ----------
Y, X = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]
SLOPES = {1: np.stack([X, Y], -1), 2: np.stack([X, Y, X * X, X * Y, Y * Y], -1)}


def level(img, mask, version):
    if version == "none":
        return img
    if version.startswith("blur"):
        smooth = ndi.gaussian_filter(img, W / 8)
        return img - smooth if version == "blur subtract" else img / (smooth + 0.05)
    terms = SLOPES[int(version[-1])]
    inside = np.zeros_like(mask, bool)
    for k in range(5):
        inside |= ndi.binary_erosion(mask == k, iterations=5)
    inside[::2] = inside[:, ::2] = False                # a quarter of the pixels is plenty
    use = inside
    for _ in range(3):                                  # fit, drop the 10% that fit worst (dust, holes), fit again
        A = np.concatenate([np.stack([mask[use] == k for k in range(5)], -1), terms[use]], 1).astype(float)
        solution = np.linalg.lstsq(A, img[use], rcond=None)[0]
        everything = solution[:5][mask] + terms @ solution[5:]
        miss = np.abs(img - everything)
        use = inside & (miss <= np.percentile(miss[inside], 90))
    return (img - terms @ solution[5:]).astype(np.float32)


# ---------- Grades 1 and 2 ----------
def features(img):
    """Will's three numbers per pixel: local brightness (two sizes) and local contrast."""
    m = ndi.gaussian_filter(img, 3)
    sd = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 3) - m * m, 0))
    F = np.stack([m, ndi.gaussian_filter(img, 8), np.log(sd + 1e-3)], -1).reshape(-1, 3)
    return (F - F.mean(0)) / (F.std(0) + 1e-6)


def self_fit(F, mask):
    """Average log-probability of each pixel's own label. Also the same, counting every class equally."""
    L = mask.reshape(-1, 1)
    model = S._gauss_fit(F, L, np.ones(len(L), bool), per=10 ** 9)        # all pixels, so no random choice
    lp = np.maximum(S._gauss_lp(model, F)[np.arange(len(L)), L[:, 0]], -20)  # -20 = "very unlikely", stops outliers
    return lp.mean(), np.mean([lp[L[:, 0] == k].mean() for k in model])


def edges(img, mask):
    g = ndi.gaussian_gradient_magnitude(img, 1.5)
    border = np.zeros_like(mask, bool)
    border[:, 1:] |= mask[:, 1:] != mask[:, :-1]
    border[1:] |= mask[1:] != mask[:-1]
    return g[border].mean() / np.median(g)


# ---------- Grade 3: no image needed ----------
def physics(mask):
    """Three counts of things a real lamella should not have (0 is ideal, except pieces, where 1 is)."""
    lam = mask == LAMELLA
    pieces = ndi.label(lam)[1]
    # On which side of the lamella is Pt? Count touching pixels in each direction, then take the smaller of two
    # opposite sides. If Pt is on one side only, that is 0
    pt = mask == PT
    below, above = (lam[:-1] & pt[1:]).sum(), (lam[1:] & pt[:-1]).sum()
    right, left = (lam[:, :-1] & pt[:, 1:]).sum(), (lam[:, 1:] & pt[:, :-1]).sum()
    touching = below + above + left + right
    pt_wrong_side = (min(below, above) + min(left, right)) / touching if touching else 0.0
    # Vacuum regions whose surroundings are at least 90% lamella
    trapped = 0
    blobs, n = ndi.label(mask == VACUUM)
    for k, box in enumerate(ndi.find_objects(blobs), 1):
        box = tuple(slice(max(0, s.start - 1), s.stop + 1) for s in box)
        blob = blobs[box] == k
        ring = ndi.binary_dilation(blob) & ~blob
        if ring.any() and (mask[box][ring] == LAMELLA).mean() >= 0.9:
            trapped += int(blob.sum())
    return pieces, pt_wrong_side, trapped


def rank(v):
    return rankdata(v)                                  # 1 = worst of the 4, 4 = best, ties share


def vacuum_shade(img, mask):
    """How much does brightness slope across the vacuum? 0 to 1 scale."""
    m = ndi.binary_erosion(mask == VACUUM, iterations=4)
    if m.sum() < 3000:
        return 0.0
    A = np.column_stack([np.ones(m.sum()), SLOPES[2][m]])
    return float(np.subtract(*np.percentile(A @ np.linalg.lstsq(A, img[m], rcond=None)[0], [95, 5])))


# ---------- Choose 20 dev images: 9 with the most vacuum shading, img_0162 (Fred asked about it), 10 random ----------
shade = {i: vacuum_shade(load_image(i), read(rows[i]["label_A"])[::2, ::2]) for i in DEV}
print(f"Slope across the vacuum, all {len(DEV)} dev images: median {np.median(list(shade.values())):.3f}, "
      f"above 0.05 in {sum(v > 0.05 for v in shade.values())}, above 0.10 in {sum(v > 0.10 for v in shade.values())}")
shaded, used = [], {SEQ["img_0162"]}
for i in sorted(DEV, key=lambda i: -shade[i]):
    if SEQ[i] not in used and len(shaded) < 9:
        shaded.append(i)
        used.add(SEQ[i])
rng, others = np.random.default_rng(0), []
for i in rng.permutation(DEV):
    if SEQ[i] not in used and len(others) < 10:
        others.append(str(i))
        used.add(SEQ[i])
IMAGES = shaded + ["img_0162"] + others
print("shaded:", shaded, "\nothers:", others)

# ---------- Grade everything ----------
records, pictures = [], {}
for i in IMAGES:
    start = time.time()
    img = load_image(i)
    order = np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)      # Will's shuffle, hides the slot letters
    masks = np.stack([read(rows[i][f"label_{s}"])[::2, ::2] for s in "ABCD"])[order].astype(np.uint8)
    ph = np.array([physics(m) for m in masks], float)
    physics_rank = sum(rank(-ph[:, c]) for c in range(3))
    for version in VERSIONS:
        block = []
        for n, m in enumerate(masks):
            flat = level(img, m, version)
            F = features(flat)
            fit, fit_by_class = self_fit(F, m)
            # How wide is the vacuum's brightness, compared with the step from vacuum to bulk?
            b = ndi.gaussian_filter(flat, 3)
            vac, bulk = (ndi.binary_erosion(m == k, iterations=4) for k in (VACUUM, BACKGROUND))
            step = b[bulk].mean() - b[vac].mean() if vac.any() and bulk.any() else np.nan
            block.append(dict(image=i, group="shaded" if i in shaded else "img_0162" if i == "img_0162" else "other",
                              vacuum_shade=shade[i], version=version, mask=n + 1, self_fit=fit, self_fit_by_class=fit_by_class,
                              edges=edges(flat, m), pieces=ph[n, 0], pt_wrong_side=ph[n, 1], trapped_vacuum=ph[n, 2],
                              physics=physics_rank[n], vacuum_spread=b[vac].std() / step if vac.any() else np.nan))
            if n == 0 and i in (shaded[0], "img_0162"):
                pictures[i, version] = flat
        # total = add up the within-image ranks of the three grades
        total = rank([r["self_fit"] for r in block]) + rank([r["edges"] for r in block]) + rank(physics_rank)
        for r, v in zip(block, total):
            r["total"] = v
        records += block
    for r in records[-4 * len(VERSIONS):]:
        r["seconds_per_image"] = time.time() - start
t = pd.DataFrame(records)

# ---------- Only now look at the answers ----------
key = {r["image_id"]: r for r in csv.DictReader(open(DATA / "key.csv")) if r["image_id"] in IMAGES}
who, accuracy = {}, {}
for i in IMAGES:
    order = np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)
    made_by = np.array([key[i][s] for s in "ABCD"])[order]
    L = np.stack([read(rows[i][f"label_{s}"])[::2, ::2] for s in "ABCD"])[order]
    right = L[list(made_by).index("proofread")]
    for n in range(4):
        who[i, n + 1], accuracy[i, n + 1] = made_by[n], float((L[n] == right).mean())
t["made_by"] = [who[k] for k in zip(t["image"], t["mask"])]
t["accuracy"] = [accuracy[k] for k in zip(t["image"], t["mask"])]
t.to_csv(HERE / "standalone.csv", index=False, float_format="%.6g")


def table(version, grade, images=IMAGES):
    s = t[t["version"] == version].set_index(["image", "mask"])[grade].unstack().loc[images].to_numpy()
    return s, np.array([[who[i, n + 1] == "proofread" for n in range(4)] for i in images])


def picks(s):
    top = np.isclose(s, s.max(1, keepdims=True))
    return top / top.sum(1, keepdims=True)              # ties share the pick


print(f"\nTime: {t.groupby('image')['seconds_per_image'].first().mean():.1f} s per image (4 masks x 5 versions)")
summary = []
for grade in GRADES + ["total"]:
    for version in VERSIONS if grade != "physics" else ["none"]:
        s, truth = table(version, grade)
        before = picks(table("none", grade)[0])
        p = picks(s)
        changed = 1 - (p * before).sum(1) / np.maximum((before ** 2).sum(1), (p ** 2).sum(1))
        d = t[(t["version"] == version) & (t["made_by"] != "proofread")]
        within = [spearmanr(g[grade], g["accuracy"]).statistic for _, g in d.groupby("image") if g[grade].nunique() > 1]
        summary.append(dict(grade=grade, version=version, top_pick_changed=(changed > 0.01).sum(), hits_of_20=(p * truth).sum(),
                            changed_shaded=(changed[:9] > 0.01).sum(), hits_shaded_of_9=(p * truth)[:9].sum(),
                            rho_accuracy_pooled=np.nan if grade == "total" or grade == "physics" else spearmanr(d[grade], d["accuracy"]).statistic,
                            rho_accuracy_within=np.mean(within)))
summary = pd.DataFrame(summary)
summary.to_csv(HERE / "summary.csv", index=False, float_format="%.4f")
print("\nTop pick compared with no levelling, and hits (chance = 5 of 20). Rho = rank correlation with true accuracy, 3 model masks only")
print(summary.to_string(index=False, float_format=lambda v: f"{v:.2f}"))

print("\nSpread of vacuum brightness, as a share of the step from vacuum to bulk (smaller = cleaner)")
spread = t.groupby(["image", "version"])["vacuum_spread"].mean().unstack()[VERSIONS].loc[IMAGES]
spread.insert(0, "slope", [shade[i] for i in IMAGES])
print(spread.round(3).to_string())
print("median, shaded:", spread.loc[shaded, VERSIONS].median().round(3).to_dict(), "\nmedian, others:", spread.loc[others, VERSIONS].median().round(3).to_dict())
print("images where the spread narrowed:", {v: int((spread[v] < spread["none"]).sum()) for v in VERSIONS[1:]})

print("\nSelf fit of each class in the two examples, and the physics counts")
for i in (shaded[0], "img_0162"):
    d = t[(t["image"] == i)]
    print(i)
    print(d[d["version"] == "none"][["mask", "made_by", "accuracy", "self_fit", "edges", "pieces", "pt_wrong_side", "trapped_vacuum", "total"]].round(4).to_string(index=False))
    print("   top pick by version, self fit:", {v: int(d[d["version"] == v].set_index("mask")["self_fit"].idxmax()) for v in VERSIONS},
          " edges:", {v: int(d[d["version"] == v].set_index("mask")["edges"].idxmax()) for v in VERSIONS})
ph = t[t["version"] == "none"].groupby("made_by")[["pieces", "pt_wrong_side", "trapped_vacuum"]]
print("\nPhysics counts, average by who made the mask\n", ph.mean().round(3).to_string())

# ---------- Figure ----------
fig, axes = plt.subplots(2, 5, figsize=(20, 6.4))
for row, i in zip(axes, (shaded[0], "img_0162")):
    for ax, version in zip(row, VERSIONS):
        a = pictures[i, version]
        ax.imshow(a, cmap="gray", vmin=np.percentile(a, 1), vmax=np.percentile(a, 99))
        ax.set_title(f"{i}: {version}")
        ax.axis("off")
fig.suptitle("The same image after each kind of levelling (contrast stretched separately in each picture)")
fig.tight_layout()
fig.savefig(HERE / "levelling.png", dpi=110)
print("\nSaved standalone.csv, summary.csv and levelling.png")
