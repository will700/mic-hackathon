# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "pandas", "pillow"]
# ///
"""Question sheets for PLAN-3.md: the same places asked as "which material" and as "which outline fits, A or B".
uv run workspaces/yoel/review-order/ab.py <empty folder outside the repository>"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
R = Path(__file__).resolve().parents[3]; O = R / "data/_work/review_order"; TO = Path(sys.argv[1]); TO.mkdir(parents=True, exist_ok=True)
N = ["Background", "Platinum", "Lamella", "Crack", "Vacuum"]; RGB = np.array([[0, 0, 0], [245, 166, 35], [46, 190, 89], [229, 56, 59], [242, 210, 27]], float); S, PER = 400, 4
seq = {i: c["cluster_id"] for c in json.loads((R / "shared/splits/lamella_split.json").read_text())["clusters"] for i in c["ids"]}
d = pd.read_csv(O / "gains_app.csv"); d = d[(d.sure > .75) & (d.others >= 0)]; d["seq"] = d.case.map(seq); d = d.sample(frac=1, random_state=3).drop_duplicates(["case", "x0", "y0", "x1", "y1"])
half = [g[g.groupby("seq").cumcount() < 6].head(60) for _, g in d.groupby("real")]; print("false alarms, real:", [len(h) for h in half], "sequences:", pd.concat(half).seq.nunique())
d = pd.concat(half).sample(frac=1, random_state=5).reset_index(drop=True); d["q"] = d.index + 1; d["a_is"] = np.where(np.random.default_rng(11).random(len(d)) < .5, "mask", "others"); font = ImageFont.load_default(28)

def draw(r):
    z = np.load(O / "cache" / f"{r.case}.npz"); m = z["m"][:, ::2, ::2]; i = list(z["src"]).index(r.source); img = z["img"].astype(np.float32); img = img[..., 0] if img.ndim == 3 else img
    g = img[:img.shape[0] // 2 * 2, :img.shape[1] // 2 * 2].reshape(img.shape[0] // 2, 2, -1, 2).mean((1, 3)); lo, hi = np.percentile(g, (.5, 99.5)); g = (np.clip((g - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)
    lab, _ = ndi.label(np.mean([m[k] != m[i] for k in range(3) if k != i], 0) >= .5, np.ones((3, 3))); reg = lab == r.k; assert reg.sum() == r.size, (r.case, reg.sum(), r.size)
    mine, theirs = m[i].copy(), m[i].copy(); theirs[reg] = r.others; H, W = g.shape; h, w = r.y1 - r.y0, r.x1 - r.x0; side = min(max(int(max(h, w) * 1.8), 90), max(H, W)); y, x = [int(np.clip(c - side // 2, 0, max(0, n - side))) for c, n in (((r.y0 + r.y1) // 2, H), ((r.x0 + r.x1) // 2, W))]
    crop = lambda a, how: np.asarray(Image.fromarray(a).crop((x, y, x + side, y + side)).resize((S, S), how)); base = np.repeat(crop(g, Image.LANCZOS)[..., None], 3, 2).astype(float)
    whole = Image.fromarray(g).convert("RGB"); s = S / max(H, W); whole = whole.resize((round(W * s), round(H * s)), Image.LANCZOS); ImageDraw.Draw(whole).rectangle([x * s, y * s, (x + side) * s - 1, (y + side) * s - 1], outline=(255, 40, 200), width=2)
    e = crop(reg, Image.NEAREST); ring = ndi.binary_dilation(e, iterations=3) & ~ndi.binary_dilation(e, iterations=1); lit = base.copy(); lit[ring] = [255, 40, 200]
    def view(a):
        a = crop(a, Image.NEAREST); out = base.copy(); on = a > 0; out[on] = .78 * out[on] + .22 * RGB[a[on]]
        for k in range(1, 5): q = a == k; b = q & ~ndi.binary_erosion(q, iterations=3, border_value=1); out[b] = RGB[k]
        return out
    two = [view(mine), view(theirs)]; two = two if r.a_is == "mask" else two[::-1]; return whole, base, lit, *two

def page(pics, names, to):
    h = S + 42; w = len(pics[0]) * (S + 10); p = Image.new("RGB", (w, h * len(pics)), "white"); dr = ImageDraw.Draw(p)
    for j, (row, q) in enumerate(zip(pics, names)):
        dr.text((6, j * h + 4), f"Question {q}", fill="black", font=font)
        for c, im in enumerate(row):
            p.paste(im if isinstance(im, Image.Image) else Image.fromarray(im.astype(np.uint8)), (c * (S + 10), j * h + 38))
            if len(row) == 4 and c > 1: dr.text((c * (S + 10) + 6, j * h + 4), "AB"[c - 2], fill="black", font=font)
    p.save(to)
all_ = [draw(r) for r in d.itertuples()]; blind = []
for r in d.itertuples(): blind.append(f"{r.q}: " + " or ".join(N[k] for k in sorted({r.says, r.others}, key=lambda k: (k == 0, k))) + ", or something else")
for s in range(0, len(d), PER):
    q = range(s + 1, min(s + PER, len(d)) + 1); page([all_[i - 1][:3] for i in q], q, TO / f"material_{s // PER + 1:02d}.png"); page([(all_[i - 1][0], *all_[i - 1][2:]) for i in q], q, TO / f"outline_{s // PER + 1:02d}.png")
(TO / "questions_material.txt").write_text("\n".join(blind)); ex = [Image.open(p) for p in sorted(O.glob("example_*.png"))]; p = Image.new("RGB", (max(e.width for e in ex), sum(e.height + 10 for e in ex)), "white"); y = 0
for e in ex: p.paste(e, (0, y)); y += e.height + 10
p.save(TO / "examples.png"); d[["q", "case", "source", "k", "seq", "size", "real", "says", "others", "true", "a_is", "gtrue"] if "gtrue" in d else ["q", "case", "source", "k", "seq", "size", "real", "says", "others", "true", "a_is"]].to_csv(O / "ab_key.csv", index=False)
