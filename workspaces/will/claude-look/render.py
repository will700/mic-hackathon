# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pillow"]
# ///
"""Pictures for the blind 'Claude looks' test: the views Claude used to pick the best WL014 candidate, for any placenta volume.

usage: uv run render.py            -> data/_work/claude-look/calls/cNN/{sheet_1,sheet_2,zoom_1,zoom_2}.png, numbers.txt ; keys/cNN.json
Each call shuffles the 10 candidates into slots A to J (its own shuffle) and shows no volume name, file number or true label.
Nothing here reads a true label. Calls: CALLS below.
"""
import glob, json, os, re, sys
import numpy as np, tifffile, scipy.ndimage as ndi
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../..")); R = f"{REPO}/data/placenta/Hackathon"
OUT = f"{REPO}/data/_work/claude-look"; L = "ABCDEFGHIJ"
SLICES = {1: (129, 299), 2: (214, 419)}   # two slice sets, fixed before any result
# call id: (volume, slice set, numbers shown?)
CALLS = {"c01": ("WL011", 1, False), "c02": ("WL019", 1, False), "c03": ("WL011", 2, False), "c04": ("WL019", 2, False),
         "c05": ("WL011", 1, True), "c06": ("WL019", 1, True), "c07": ("WL011", 2, True), "c08": ("WL019", 2, True),
         "c09": ("WL006", 1, True), "c10": ("WL007", 1, True)}


def tag(a, t, w=120):
    im = Image.fromarray(a); d = ImageDraw.Draw(im); d.rectangle([0, 0, w, 16], fill=(0, 0, 0)); d.text((3, 2), t, fill=(255, 255, 255)); return np.array(im)


def grid(tiles, w=4, s=512):
    h = -(-len(tiles) // w); out = np.zeros((h * s, w * s, 3), np.uint8)
    for k, t in enumerate(tiles): out[(k // w) * s:(k // w + 1) * s, (k % w) * s:(k % w + 1) * s] = t
    return out


def render(call, c, sset, numbers, img, ids, M):
    rng = np.random.default_rng(int.from_bytes(call.encode(), "big"))
    perm = rng.permutation(len(ids)); n = len(ids); d = f"{OUT}/calls/{call}"; os.makedirs(d, exist_ok=True); os.makedirs(f"{OUT}/keys", exist_ok=True)
    json.dump(dict(call=call, volume=c, slice_set=sset, numbers=numbers, slots={L[k]: ids[i] for k, i in enumerate(perm)}), open(f"{OUT}/keys/{call}.json", "w"))
    vote = M.sum(0, dtype=np.uint8); maj = vote > n / 2; lo, hi = np.percentile(img[::4, ::4, ::4], [1, 99])
    g8 = lambda g: (np.clip((g - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)
    for si, z in enumerate(SLICES[sset], 1):
        g = g8(img[z]); rgb = np.stack([g] * 3, -1); v = vote[z].astype(float)
        vm = np.zeros((512, 512, 3), np.uint8); vm[..., 0] = (255 * (1 - v / n) * (v > 0)).astype(np.uint8); vm[..., 1] = (255 * v / n).astype(np.uint8)
        tiles = [tag(rgb, "scan"), tag(vm, "how many mark it", 150)]
        for k, i in enumerate(perm):
            m = M[i, z]; o = rgb.astype(float).copy(); o[m] = o[m] * 0.55 + np.array([0, 200, 255]) * 0.45
            miss, extra = maj[z] & ~m, m & ~maj[z]
            o[miss] = o[miss] * 0.4 + np.array([255, 40, 40]) * 0.6; o[extra] = o[extra] * 0.4 + np.array([255, 220, 0]) * 0.6
            tiles.append(tag(o.astype(np.uint8), L[k], 20))
        Image.fromarray(grid(tiles)).save(f"{d}/sheet_{si}.png")
        # zoom: the 128 px window with the most disputed pixels (2 to n-2 votes) that also has scan contrast
        dis = ((vote[z] >= 2) & (vote[z] <= n - 2)).astype(float); cs = ndi.uniform_filter(dis, 128, mode="constant")[64:-64, 64:-64]
        y0, x0 = np.unravel_index(cs.argmax(), cs.shape); k4 = np.ones((4, 4), np.uint8)
        gz = np.kron(g[y0:y0 + 128, x0:x0 + 128], k4); base = np.stack([gz] * 3, -1); tiles = [tag(base, "scan, 4x zoom", 110)]
        for k, i in enumerate(perm):
            mz = np.kron(M[i, z, y0:y0 + 128, x0:x0 + 128], k4.astype(bool)); e = mz & ~ndi.binary_erosion(mz, iterations=2)
            t = base.copy(); t[e] = [0, 255, 255]; tiles.append(tag(t, L[k], 20))
        Image.fromarray(grid(tiles)).save(f"{d}/zoom_{si}.png")
    if numbers:   # the label-free numbers Claude had for WL014, whole volume
        D = np.array([[2 * (M[i] & M[j]).sum() / (M[i].sum() + M[j].sum()) if i != j else np.nan for j in range(n)] for i in range(n)])
        rows = ["slot | share of the volume marked | median overlap (Dice) with the other nine | loose pieces | holes"]
        for k, i in enumerate(perm):
            h = M[i][::2, ::2, ::2]; rows.append(f"{L[k]} | {M[i].mean():.3f} | {np.nanmedian(D[i]):.3f} | {ndi.label(h)[1]} | {ndi.label(~h)[1] - 1}")
        open(f"{d}/numbers.txt", "w").write("\n".join(rows) + "\n")
    print(call, "done", flush=True)


if __name__ == "__main__":
    for c in sorted({v[0] for v in CALLS.values()}):
        f = sorted(glob.glob(f"{R}/segmentations/{c}_pred_*.tif")); ids = [re.search(r"_pred_(\d+)", x)[1] for x in f]
        img = tifffile.imread(f"{R}/image/{c}.tif"); M = np.stack([tifffile.imread(x) > 0 for x in f])
        for call, (cc, sset, numbers) in CALLS.items():
            if cc == c: render(call, c, sset, numbers, img, ids, M)
