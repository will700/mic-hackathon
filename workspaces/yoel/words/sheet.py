"""Two folders of pictures (shots.py) side by side on one sheet: uv run --with pillow python workspaces/yoel/words/sheet.py BEFORE AFTER OUT.png"""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont
a, b, out = map(pathlib.Path, sys.argv[1:]); names = sorted(x.stem for x in a.glob("*.png")); W, H, gap, top = 1440, 900, 40, 70
font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 34) if pathlib.Path("/System/Library/Fonts/Helvetica.ttc").exists() else ImageFont.load_default(34)
sheet = Image.new("RGB", (2 * W + 3 * gap, len(names) * (H + top) + gap), "#d9d9d9"); d = ImageDraw.Draw(sheet)
for k, n in enumerate(names):
    for j, (folder, word) in enumerate(((a, "before"), (b, "after"))):
        x, y = gap + j * (W + gap), k * (H + top) + top; sheet.paste(Image.open(folder / f"{n}.png").convert("RGB").resize((W, H)), (x, y)); d.text((x, y - 52), f"{n.partition(' ')[2].capitalize()}, {word}", fill="#111", font=font)
out.parent.mkdir(parents=True, exist_ok=True); sheet.save(out, optimize=True); print(out, sheet.size)
