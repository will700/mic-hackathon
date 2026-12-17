# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pillow"]
# ///
"""The 3D pictures for scenes.html, from real data: slices of one vesicle and one placenta volume with a given mask in colour
(1c: a volume is a stack of 2D images), and for the weighted vote of 2a the eight given vesicle masks on one slice, the vote of
the others, and what judge v7 gives each mask.
usage: uv run slices.py OUT     (OUT is the assets folder of assets.py; needs data/cryoet and data/placenta)"""
import sys, json, glob, pathlib, numpy as np, tifffile
from PIL import Image
from scipy import ndimage as N
REPO = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(REPO / 'shared/app'))
from mask_inbox.judge.v7 import volumes
OUT = pathlib.Path(sys.argv[1]); (OUT / 'stack').mkdir(parents=True, exist_ok=True)
VES, PLA = REPO / 'data/cryoet/CryoET_Synaptic_Vesicle', REPO / 'data/placenta/Hackathon'
GOLD, GREEN = (245, 166, 35), (46, 158, 79)

def grey(a, lo=1, hi=99):
    a = a.astype(np.float32); l, h = np.percentile(a, (lo, hi)); return np.stack([((a - l) / (h - l)).clip(0, 1) * 255] * 3, -1)

def paint(g, m, col, al=.55, line=True):
    f = g.copy(); f[m] = f[m] * (1 - al) + np.array(col) * al
    if line: e = m & ~N.binary_erosion(m, iterations=1); f[e] = col
    return f

def save(f, name, size=None):
    im = Image.fromarray(np.asarray(f).clip(0, 255).astype('uint8'))
    if size: im = im.resize(size, Image.LANCZOS)
    im.save(OUT / name, quality=92)

# vesicles: CryoET020, a crop around the vesicles, lightly smoothed so that a slice reads at a small size
case = 'CryoET020'; img = tifffile.imread(VES / f'image/{case}.tiff'); files = sorted(glob.glob(str(VES / f'segmentations/{case}_pred_*.tif')))
masks = [tifffile.imread(f) > 0 for f in files]; names = [pathlib.Path(f).stem.split('_pred_')[1] for f in files]
scores, middle, _ = volumes.vote(masks)
best = int(np.argmax(scores)); zz, yy, xx = np.where(np.sum(masks, 0) >= 4); (y0, y1), (x0, x1) = np.percentile(yy, (3, 97)), np.percentile(xx, (3, 97))
c = int(min(max(y1 - y0, x1 - x0) // 2 + 24, 256)); cy, cx = int(np.clip((y0 + y1) // 2, c, 512 - c)), int(np.clip((x0 + x1) // 2, c, 512 - c)); box = np.s_[cy - c:cy + c, cx - c:cx + c]
sm = N.gaussian_filter(img, (1, 1.5, 1.5)); lo, hi = np.percentile(sm[:, box[0], box[1]], (1, 99))
G = lambda z: np.stack([((sm[z][box] - lo) / (hi - lo)).clip(0, 1) * 255] * 3, -1)
zs = np.linspace(*np.percentile(zz, (8, 92)), 9).round().astype(int)
for k, z in enumerate(zs): save(paint(G(z), masks[best][z][box], GOLD), f'stack/vesicles_{k}.jpg', (480, 480))
# the eight masks on the slice where they differ most, and the vote of the others for the first shown
z = int(np.argmax([(np.any(masks, 0)[i] & ~np.all(masks, 0)[i])[box].sum() for i in range(len(img))]))
for i, m in enumerate(masks): save(paint(G(z), m[z][box], GOLD), f'stack/vote_{i}.jpg', (360, 360))
share = np.mean([m[z][box] for m in masks], 0); f = G(z); a = (share * .8)[..., None]; save(f * (1 - a) + np.array(GOLD) * a, 'stack/vote_all.jpg', (720, 720))
json.dump(dict(case=case, names=names, scores=scores, order=[int(i) for i in np.argsort(scores)[::-1]], slice=z), open(OUT / 'stack/vote.json', 'w'))
print(open(OUT / 'stack/vote.json').read())

# placenta: WL011, the top corner block
case = 'WL011'; c = 256; img = tifffile.imread(PLA / f'image/{case}.tif')[:, :c, -c:]; files = sorted(glob.glob(str(PLA / f'segmentations/{case}_pred_*.tif')))
first = 2  # pred_039, of the ten given masks the nearest to the label (overlap 0.91)
m = tifffile.imread(files[first])[:, :c, -c:] > 0; print(case, 'mask', files[first][-12:], 'marks', round(float(m.mean()) * 100), '% of the block')
lo, hi = np.percentile(img, (1, 99)); zs = np.linspace(20, img.shape[0] - 21, 9).round().astype(int)
for k, z in enumerate(zs):
    g = np.stack([((img[z] - lo) / (hi - lo)).clip(0, 1) * 255] * 3, -1); save(paint(g, m[z], GREEN, .38), f'stack/placenta_{k}.jpg', (480, 480))
