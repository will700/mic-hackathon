# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "pandas", "tifffile", "imagecodecs", "pillow", "scikit-learn", "scikit-image"]
# ///
"""Draws strategy.html: the chosen review order on one real lamella dev image. Numbers come from EVAL.md.
uv run workspaces/yoel/review-order/strategy_picture.py"""
import base64, io
from pathlib import Path
import numpy as np, pandas as pd
from PIL import Image
from scipy import ndimage as ndi
from skimage.measure import find_contours
import places as P
from places import readers, shrink, overnight_judge, FLAT, SUSPECT
from mask_inbox.judging import fewer_points
ID, H = "img_0053", Path(__file__).parent
d = pd.read_csv(P.R / "data/_work/review_order/gains.csv"); d = d[d.case == ID].sort_values("size", ascending=False)
_, _, _, path, masks, _ = next(j for j in P.jobs() if j[2] == ID and j[1].startswith("3"))
img, _ = readers.image(path); ms = [readers.mask(p, s, img.shape, P.OBJECTS["lamella"]["classes"]) for s, p in masks]
said = overnight_judge(img, ms, "lamella"); i = int(np.argmax([m["rank_score"] for m in said["masks"]])); f = max(1, -(-max(img.shape) // FLAT))
lab, _ = ndi.label(shrink(np.asarray(said["masks"][i]["map"])[None] >= SUSPECT, 1, f, "most").astype(bool), np.ones((3, 3, 3))); lab = lab[0]
g = shrink(img[None], 1, f, "mean")[0]; lo, hi = np.percentile(g, (.5, 99.5)); g = (np.clip((g - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)
x0, y0, x1, y1 = 190, 0, 580, g.shape[0]; b = io.BytesIO(); Image.fromarray(g[y0:y1, x0:x1]).resize(((x1 - x0) * 2, (y1 - y0) * 2), Image.LANCZOS).save(b, "JPEG", quality=72)
src = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
def shape(k):
    out = []
    for c in find_contours(np.pad(lab == k, 1).astype(float), .5):
        if len(c) > 8: out.append("M" + "L".join(f"{x - 1 - x0:.0f} {y - 1 - y0:.0f}" for y, x in fewer_points(c, .6)) + "Z")
    ys, xs = np.nonzero(ndi.distance_transform_edt(lab == k) == ndi.distance_transform_edt(lab == k).max()); return "".join(out), xs[0] - x0, ys[0] - y0
S = [(*shape(r.k), r.sure > .75) for r in d.itertuples()]
def view(new):
    order = sorted(range(len(S)), key=lambda n: (not S[n][3], n)) if new else range(len(S)); marks = pins = ""
    for n, j in enumerate(order, 1):
        p, x, y, sure = S[j]; late = new and not sure; marks += f'<path d="{p}" class="{"sure" if sure else "late" if late else "plain"}"/>'
        dx, dy = {2: (26, 0), 3: (-26, 0)}.get(j, (0, 0)); x, y = x + dx, y + dy
        if not late: pins += f'<g transform="translate({x} {y})"><circle r="13" class="{"psure" if sure else "pin"}"/><text dy="5.5">{n}</text></g>'
    return f'<svg viewBox="0 0 {x1 - x0} {y1 - y0}" role="img"><image href="{src}" width="{x1 - x0}" height="{y1 - y0}"/>{marks}{pins}</svg>'
t = (H / "strategy_template.html").read_text(); (H / "strategy.html").write_text(t.replace("{{today}}", view(False)).replace("{{new}}", view(True)))
print(d[["k", "size", "sure", "real", "says", "true", "perfect" if "perfect" in d else "wrong"]].to_string())
