"""YouTube thumbnail, idea 1: four masks of img_0146 (a dev image), three greyed with '?', the corrected one ticked.
Run: uv run --with pillow --with numpy --with tifffile workspaces/fred/branding/thumbnail.py DATA_FIBSEM_DIR"""
import sys, numpy as np, tifffile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = sys.argv[1] + "/data/hackathon/batch_06/adaptive_polish/"
img = tifffile.imread(D + "sem-A/img_0146.tif").astype(float)
masks = [tifffile.imread(D + f"sem-{s}_labels/img_0146.tif") for s in "ABCD"]  # D is the corrected one (key.csv)
print(img.shape, img.dtype, [np.unique(m)[:8] for m in masks])
if img.ndim == 3: img = img[..., 0]
lo, hi = np.percentile(img, (1, 99.5)); g = np.clip((img - lo) / (hi - lo), 0, 1)
# square crop where the masks disagree most
dis = sum((m != masks[3]).astype(float) for m in masks[:3])
H, W = g.shape; S = min(H, W, max(256, min(H, W) // 2))
best, by, bx = -1, 0, 0
for y in range(0, H - S + 1, max(1, S // 8)):
    for x in range(0, W - S + 1, max(1, S // 8)):
        v = dis[y:y+S, x:x+S].sum()
        if v > best: best, by, bx = v, y, x
COL = {1: (245,166,35), 2: (46,158,79), 3: (229,56,59), 4: (242,210,27), 5: (40,184,176)}
vals = sorted(set(np.unique(np.concatenate([np.unique(m) for m in masks]))) - {0})
pal = [(245,166,35),(46,158,79),(229,56,59),(242,210,27),(40,184,176),(29,95,224)]
cmap = {v: pal[i % len(pal)] for i, v in enumerate(vals)}
T = 282
def tile(m, grey):
    gg = g[by:by+S, bx:bx+S]; mm = m[by:by+S, bx:bx+S]
    rgb = np.stack([gg]*3, -1) * 255
    for v, c in cmap.items():
        k = mm == v; rgb[k] = rgb[k] * .5 + np.array(c) * .5
    t = Image.fromarray(rgb.astype(np.uint8)).resize((T, T), Image.LANCZOS)
    if grey:
        t = Image.blend(t, Image.new("RGB", (T, T), (247,245,239)), .45)
    return t
F = "C:/Windows/Fonts/"
big = ImageFont.truetype(F + "segoeuib.ttf", 92); mid = ImageFont.truetype(F + "segoeuib.ttf", 40)
q = ImageFont.truetype(F + "segoeuib.ttf", 150); logo_f = ImageFont.truetype(F + "segoeuib.ttf", 46)
im = Image.new("RGB", (1280, 720), (247,245,239)); d = ImageDraw.Draw(im)
# logo: five stripes and the word
for i, c in enumerate([(59,80,41),(93,124,56),(191,136,44),(138,92,48),(64,42,25)]):
    d.rectangle([60, 48 + i*10, 104, 55 + i*10], fill=c)
d.text((118, 40), "Grounded", font=logo_f, fill=(26,26,24))
d.text((58, 112), "Which mask is right?", font=big, fill=(26,26,24))
d.text((62, 232), "No ground truth needed", font=mid, fill=(82,82,82))
x0, y0, gap = 50, 345, 28
for i, m in enumerate(masks):
    x = x0 + i * (T + gap); win = i == 3
    sh = Image.new("RGBA", (T + 60, T + 60), (0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([30, 38, T + 30, T + 38], 22, fill=(60,45,20,70))
    im.paste(sh.filter(ImageFilter.GaussianBlur(14)), (x - 30, y0 - 30), sh.filter(ImageFilter.GaussianBlur(14)))
    t = tile(m, not win); mk = Image.new("L", (T, T), 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, T-1, T-1], 20, fill=255)
    im.paste(t, (x, y0), mk)
    if win:
        d.rounded_rectangle([x-7, y0-7, x+T+6, y0+T+6], 26, outline=(79,138,58), width=9)
        cx, cy, r = x + T - 34, y0 + 34, 44
        d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(79,138,58), outline=(247,245,239), width=6)
        d.line([(cx-21, cy+1), (cx-6, cy+17), (cx+22, cy-15)], fill="white", width=11, joint="curve")
    else:
        d.text((x + T/2, y0 + T/2), "?", font=q, fill=(26,26,24), anchor="mm")
out = "workspaces/fred/branding/grounded-youtube-thumbnail.png"; im.save(out); print(out, (by, bx, S))
