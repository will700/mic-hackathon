# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pandas", "pillow"]
# ///
"""The pictures of gains.py as numbered question sheets for the simulated experts, shuffled, with no file name, score or label on them.
uv run workspaces/yoel/review-order/sheets.py <empty folder outside the repository>"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parents[3]; OUT = R / "data/_work/review_order"; TO = Path(sys.argv[1]); TO.mkdir(parents=True, exist_ok=True)
N = ["Background", "Platinum", "Lamella", "Crack", "Vacuum"]; PER = 4
d = pd.read_csv(OUT / "gains.csv"); d = d[(d.object == "lamella") & (d.verdict == "review")].sample(frac=1, random_state=7).reset_index(drop=True); d["q"] = d.index + 1
font = ImageFont.load_default(30); blind, told = [], []
for r in d.itertuples():
    opts = sorted({r.says, r.others} - {-1}, key=lambda k: (k == 0, k))       # the app's own order: it does not give away the mask's answer
    if r.others == -1: opts = [r.says]
    blind.append(f"{r.q}: " + " or ".join(N[k] for k in opts) + ", or something else"); told.append(f"{r.q}: the mask says {N[r.says]}" + (f", the other masks say {N[r.others]}" if r.others >= 0 else ", the other masks do not agree with each other"))
for s in range(0, len(d), PER):
    im = [Image.open(OUT / "pictures" / f"{r.case}_{r.k}.png") for r in d.iloc[s:s + PER].itertuples()]; h = im[0].height + 44
    page = Image.new("RGB", (im[0].width, h * len(im)), "white"); dr = ImageDraw.Draw(page)
    for j, p in enumerate(im): dr.text((6, j * h + 4), f"Question {s + j + 1}", fill="black", font=font); page.paste(p, (0, j * h + 40))
    page.save(TO / f"sheet_{s // PER + 1:02d}.png")
(TO / "questions_neutral.txt").write_text("\n".join(blind)); (TO / "questions_told.txt").write_text("\n".join(told))
ex = [Image.open(p) for p in sorted(OUT.glob("example_*.png"))]; page = Image.new("RGB", (max(e.width for e in ex), sum(e.height + 10 for e in ex)), "white"); y = 0
for e in ex: page.paste(e, (0, y)); y += e.height + 10
page.save(TO / "examples.png"); d[["q", "case", "k"]].to_csv(OUT / "questions.csv", index=False); print(len(d), "questions,", -(-len(d) // PER), "sheets", page.size)
