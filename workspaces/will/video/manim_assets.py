# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pillow", "fonttools", "brotli", "qrcode", "cairosvg"]
# ///
"""Pictures for the Manim method scene (method_scene.py), from real data: dev image img_0146 with its 3 model masks, judged by judge v7,
and dev image img_0023 for the one-piece rule. Writes data/_work/video/manim_assets/*.png and judged.json.

usage: uv run manim_assets.py
"""
import json, os, sys
import numpy as np, tifffile, scipy.ndimage as ndi
from PIL import Image
from clips import lamella, overlay, SHOW, CLASSES, RED, DOUBT, ROWS, FIB, REPO, OUT

A = f"{OUT}/../manim_assets"; os.makedirs(A, exist_ok=True)
save = lambda arr, name: Image.fromarray(np.asarray(arr).astype(np.uint8)).save(f"{A}/{name}.png")

# the lab's view: one image, three model masks
g, ms, pr = lamella("img_0146"); models = [k for k in "ABCD" if k != pr]
save(g, "image")
for n, k in enumerate(models):
    save(overlay(g, ms[k], SHOW, 0.45), f"mask{n}")

# question 1: where the masks differ, on the image
differ = ~np.all([ms[k] == ms[models[0]] for k in models], 0)
f = np.repeat(g[..., None], 3, -1).astype(np.float32); ring = ndi.binary_dilation(differ, iterations=4)
f[ring] = f[ring] * 0.2 + np.array(RED) * 0.8
save(f, "differ")

# question 3: the vote, how many of the three say lamella at each pixel
votes = sum((ms[k] == 2).astype(np.float32) for k in models) / 3
f = np.repeat(g[..., None], 3, -1).astype(np.float32); col = np.array(CLASSES[2], np.float32)
f = f * (1 - 0.6 * votes[..., None]) + col * 0.6 * votes[..., None]
f[(votes > 0) & (votes < 1)] = f[(votes > 0) & (votes < 1)] * 0.3 + np.array(RED) * 0.7
save(f, "vote")

# question 2: one piece against pieces (img_0023: corrected mask, and model D with loose bits)
g2, ms2, pr2 = lamella("img_0023")
lab, n = ndi.label(ms2["D"] == 2); s = np.bincount(lab.ravel()); s[0] = 0; loose = (lab > 0) & (lab != int(np.argmax(s)))
save(overlay(g2, ms2[pr2], {2: CLASSES[2]}, 0.5), "onepiece")
f = overlay(g2, ms2["D"], {2: CLASSES[2]}, 0.5).astype(np.float32); f[loose] = RED
f[ndi.binary_dilation(loose, iterations=8) & ~ndi.binary_dilation(loose, iterations=4)] = RED
save(f, "pieces")

# what judge v7 says about the three model masks
sys.path.insert(0, f"{REPO}/shared/app")
from mask_inbox.judge.v7 import judge
im = tifffile.imread(f"{FIB}/{ROWS['img_0146']['image']}")
out = judge(im, [ms[k] for k in models], "lamella")
scores = [m["rank_score"] for m in out["masks"]]; order = [int(i) for i in np.argsort(scores)[::-1]]
wrong = [float((ms[k] != ms[pr]).mean()) for k in models]
top = order[0]; mp = np.asarray(out["masks"][top]["map"], np.float32)
base = overlay(g, ms[models[top]], SHOW, 0.30).astype(np.float32)
lvl = np.clip((mp - 0.5) / 0.5, 0, 1); dc = np.array(DOUBT, np.float32); on = mp > 0.5
mcol = np.where((lvl < .5)[..., None], dc[0] + (dc[1] - dc[0]) * (lvl * 2)[..., None], dc[1] + (dc[2] - dc[1]) * ((lvl - .5) * 2)[..., None])
base[on] = base[on] * 0.15 + mcol[on] * 0.85
save(base, "errormap")
json.dump({"order": order, "verdict": out["verdict"]["balanced"], "why": out["why"], "wrong_share": wrong, "models": models},
          open(f"{A}/judged.json", "w"), indent=1)
print(json.load(open(f"{A}/judged.json")))
