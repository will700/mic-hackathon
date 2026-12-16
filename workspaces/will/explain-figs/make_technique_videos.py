# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pillow", "scikit-image"]
# ///
"""A short looping clip per technique for the "Techniques in pictures" page of the explorer's Explain tab.

Same real example as make_technique_figs.py (lamella img_0155: a bad model mask beside a good mask). Each clip, about 8 s:
the picture -> the two masks -> what the technique looks at, wiped in -> the number it gives each mask.
The two 3D-only techniques use the given masks of vesicle tomogram CryoET008. Every frame is real data; nothing is tuned.
Writes shared/explorer/web/results/tkv_<technique>.mp4 and a poster tkv_<technique>.webp (the last frame). Needs ffmpeg.
Run from the repo root: uv run workspaces/will/explain-figs/make_technique_videos.py      (about 2 minutes)"""
import subprocess, sys
from pathlib import Path
import numpy as np, tifffile
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

R = Path.cwd(); sys.path.insert(0, str(R / "workspaces/will/explain-figs"))
import make_technique_figs as F  # noqa: E402
T = F.T; OUT = F.OUT
PW, PH, PAD, TOP, LAB, VAL = 400, 266, 12, 58, 38, 82          # panel size, gaps, caption bar, label row, value row
W, H = 2 * PW + 3 * PAD, TOP + PH + LAB + VAL + PAD
FPS = 15
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
f_cap, f_lab, f_val, f_unit = (ImageFont.truetype(BOLD, 30), ImageFont.truetype(BOLD, 19), ImageFont.truetype(BOLD, 38), ImageFont.truetype(REG, 19))   # large: the clip is half this size on a phone
INK, MUTED, BG, BAD, GOOD = (22, 24, 26), (107, 112, 117), (255, 255, 255), (201, 55, 44), (31, 138, 76)

# technique -> (question on screen, how to write its value, what the value is, optional first scene)
SPEC = {
    "fit_fisher": ("One flat grey per region: like the picture?", lambda v: f"{100 * v:.0f}%", "of the brightness explained", None),
    "fit_tex": ("Do the regions differ in graininess?", lambda v: f"{100 * v:.0f}%", "of the texture explained", "texture"),
    "fit_edge": ("Are the borders on real edges?", lambda v: f"{v:.2f}", "edge strength under the borders", "edges"),
    "fit_self": ("Can a classifier redraw the mask?", lambda v: f"{100 * v:.0f}%", "of the mask redrawn", None),
    "cond_dark": ("How much border is in the dark?", lambda v: f"{-100 * v:.0f}%", "of the borders in the dark", "dark"),
    "shape_frag": ("How many loose pieces?", None, "loose pieces", None),
    "shape_rough": ("How long is the outline?", lambda v: f"{v:.1f}", "border length for its size", None),
    "shape_area": ("How big is the object?", lambda v: f"{100 * v:.0f}%", "of the image covered", None),
    "shape_thick": ("How thick is the object?", lambda v: f"{v:.0f} px", "typical thickness", None),
    "shape_layer": ("Platinum all the way across?", lambda v: f"{100 * v:.0f}%", "of the width has platinum", None),
    "agree_median": ("Where does it stand alone?", lambda v: f"{v:.2f}", "overlap with the other masks", "three"),
    "agree_vote": ("Where does it differ from the vote?", lambda v: f"{v:.2f}", "overlap with the vote", "three"),
    "agree_fitw": ("Where does it differ from a weighted vote?", lambda v: f"{v:.2f}", "overlap with the weighted vote", "three"),
    "agree_size": ("Bigger or smaller than the vote?", lambda v: f"{100 * v:+.0f}%", "size against the vote", "three"),
}


def panel(rgb): return np.asarray(Image.fromarray(rgb).resize((PW, PH), Image.LANCZOS))


def compose(left, right, caption, labels=True, vals=None, unit=None, prefer=None, names=("BAD MASK", "GOOD MASK")):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.text((W // 2, TOP // 2), caption, font=f_cap, fill=INK, anchor="mm")
    for k, p in enumerate((left, right)):
        x = PAD + k * (PW + PAD); im.paste(Image.fromarray(p), (x, TOP)); cx = x + PW // 2
        if labels: d.text((cx, TOP + PH + LAB // 2 + 3), names[k] + ("  \u2713 rated better" if prefer == k else ""), font=f_lab, fill=(BAD, GOOD)[k], anchor="mm")
        if vals:
            d.text((cx, TOP + PH + LAB + 24), vals[k], font=f_val, fill=INK, anchor="mm")
            if vals[k]: d.text((cx, TOP + PH + LAB + 60), unit, font=f_unit, fill=MUTED, anchor="mm")
        if prefer == k: d.rectangle([x - 3, TOP - 3, x + PW + 2, TOP + PH + 2], outline=INK, width=3)
    return np.asarray(im)


def fade(a, b, n): return [(a * (1 - t) + b * t).astype(np.uint8) for t in np.linspace(0, 1, n + 2)[1:-1]]


def wipe(a, b, n):
    """b slides in over a from the left behind a bright scan line, the way the technique reads the picture."""
    out = []
    for t in np.linspace(0, 1, n):
        x = int(round(t * a.shape[1])); o = a.copy(); o[:, :x] = b[:, :x]; o[:, max(x - 3, 0):x] = 255; out.append(o)
    return out


def write(name, frames):
    p = OUT / f"tkv_{name}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(p)], stdin=subprocess.PIPE)
    for f in frames: ff.stdin.write(np.ascontiguousarray(f).tobytes())
    ff.stdin.close(); ff.wait()
    Image.fromarray(frames[-1]).save(OUT / f"tkv_{name}.webp", quality=80)
    print(f"  tkv_{name}.mp4 {len(frames) / FPS:.1f} s {p.stat().st_size // 1024} kB")


def clip(q, scenes, last, names=("BAD MASK", "GOOD MASK")):
    """scenes: list of (caption, left, right, how) with how in fade | wipe | cut; last: dict(vals, unit, prefer) for the closing frames."""
    frames = []; prev = None
    for cap, l, r, how, hold in scenes:
        lab = prev is not None
        if prev is not None and how == "fade":
            a, b = compose(prev[0], prev[1], cap, names=names), compose(l, r, cap, names=names); frames += fade(a, b, 6)
        if prev is not None and how == "wipe":
            frames += [compose(x, y, cap, names=names) for x, y in zip(wipe(prev[0], l, 20), wipe(prev[1], r, 20))]
        frames += [compose(l, r, cap, labels=lab, names=names)] * hold; prev = (l, r)
    frames += [compose(prev[0], prev[1], q, names=names, **last)] * 48
    return frames


def lamella(i="img_0155", who="model_3"):
    a, Lb = F.load(i); ctx = T.features(a, F.CFG["spacing"]); P = Lb["proofread"]; base = F.grey(a); img = panel(base)
    ms = {x: Lb[x] for x in F.MODELS}; best = max((x for x in F.MODELS if x != who), key=lambda x: (Lb[x] == P).mean())
    fit = {x: T.fit_self(a, ms[x], ctx)["value"] for x in F.MODELS}
    pre = {"texture": ("Texture: how grainy each place is", panel(F.grey(ctx["lstd"]))),
           "edges": ("Edges: where the brightness changes", panel(F.grey(np.clip(ctx["grad"] / np.percentile(ctx["grad"], 99), 0, 1)))),
           "dark": ("The darkest parts of the picture", panel(F.tint(base, ctx["dark"], F.BLUE, .45)))}
    for t, (q, fmt, unit, first) in SPEC.items():
        if t in T.OTHERS:
            pair = []
            for x in (who, best):
                oth = [ms[y] for y in F.MODELS if y != x]
                pair.append((ms[x], F.run(t, a, ms[x], ctx, oth, [fit[y] for y in F.MODELS if y != x]), oth))
            names = ("BAD MASK", "BEST MODEL MASK")
        else:
            pair = [(Lb[who], F.run(t, a, Lb[who], ctx), None), (P, F.run(t, a, P, ctx), None)]; names = ("BAD MASK", "GOOD MASK")
        m = [panel(F.paint(base, x[0])) for x in pair]; v = [panel(F.view(t, a, x[0], ctx, x[1], x[2])) for x in pair]
        vals = [x[1]["reason"].split(" small")[0] for x in pair] if fmt is None else [fmt(x[1]["value"]) for x in pair]
        b, g = pair[0][1]["value"], pair[1][1]["value"]
        prefer = None if (t in T.TWO_SIDED or vals[0] == vals[1]) else (0 if b > g else 1)
        scenes = [("The picture", img, img, "cut", 12)]
        if first == "three":
            for k, x in enumerate(F.MODELS): one = panel(F.paint(base, ms[x])); scenes.append((f"Three masks of it: mask {k + 1}", one, one, "fade", 9))
            scenes.append(("Judge these two", m[0], m[1], "fade", 14))
        else:
            scenes.append(("Two masks of it", m[0], m[1], "fade", 16))
            if first: scenes.append((pre[first][0], pre[first][1], pre[first][1], "fade", 16))
        scenes.append((q, v[0], v[1], "wipe", 10))
        write(t, clip(q, scenes, dict(vals=vals, unit=unit, prefer=prefer), names))


def vesicles(case="CryoET008"):
    Dv = R / "data/cryoet/CryoET_Synaptic_Vesicle"; S = 220
    img = tifffile.imread(Dv / "image" / f"{case}.tiff").astype(np.float32)
    fs = sorted((Dv / "segmentations").glob(f"{case}_pred_*.tif")); ms = [(tifffile.imread(f) > 0).astype(np.uint8) for f in fs]
    zj = [T.shape_zjump(img, m, {}, fg=[1]) for m in ms]; m = ms[int(np.argmin([r["value"] for r in zj]))]
    z = int(np.argmax((m[1:] != m[:-1]).sum((1, 2)))); ys, xs = np.nonzero(m[z] != m[z + 1]); cy, cx = int(np.median(ys)), int(np.median(xs))
    y0 = int(np.clip(cy - int(S * PH / PW) // 2, 0, m.shape[1] - int(S * PH / PW))); x0 = int(np.clip(cx - S // 2, 0, m.shape[2] - S)); sl = (slice(y0, y0 + int(S * PH / PW)), slice(x0, x0 + S))
    g = lambda k: F.grey(ndi.gaussian_filter(img[k], 1))[sl]
    zs = list(range(max(z - 4, 0), min(z + 5, len(m) - 1)))
    scenes = [(f"Slice {k} of a 3D mask", panel(F.tint(g(k), m[k][sl] > 0, F.ORA, .75)), panel(F.tint(g(k + 1), m[k + 1][sl] > 0, F.ORA, .75)), "cut", 7) for k in zs]
    ch = panel(F.tint(F.tint(g(z + 1), (m[z][sl] > 0) & (m[z + 1][sl] > 0), F.ORA, .35), m[z][sl] != m[z + 1][sl], F.RED, .9))
    scenes.append(("Does it jump between slices?", panel(F.tint(g(z), m[z][sl] > 0, F.ORA, .75)), ch, "wipe", 10))
    r = zj[int(np.argmin([x["value"] for x in zj]))]
    write("shape_zjump", clip("Red: what changed between slices", scenes, dict(vals=["", f"{-r['value']:.1f}x"], unit="change between slices, against within one"), ("ONE SLICE", "THE NEXT SLICE")))
    fr = np.zeros(m.shape[1:], bool); fr[:10] = fr[-10:] = True; fr[:, :10] = fr[:, -10:] = True
    val = [float((x[:, fr] > 0).mean() / max((x > 0).mean(), 1e-9)) for x in ms]; k, gk = int(np.argmax(val)), int(np.argmin(val)); z = int(np.argmax(ms[k][:, fr].sum(1)))
    base = F.grey(ndi.gaussian_filter(img[z], 1)); sq = lambda o: panel(o[:int(o.shape[1] * PH / PW)])
    mk = [sq(F.tint(base, ms[j][z] > 0, F.ORA, .8)) for j in (k, gk)]
    vw = [sq(F.tint(F.tint(F.tint(base, ms[j][z] > 0, F.ORA, .8), ndi.binary_dilation(fr, iterations=6), F.BLUE, .35), ndi.binary_dilation(fr, iterations=6) & (ms[j][z] > 0), F.RED, 1)) for j in (k, gk)]
    scenes = [("A slice of a 3D picture", sq(base), sq(base), "cut", 12), ("Two masks of it", mk[0], mk[1], "fade", 16), ("Is the mask piled up along the frame?", vw[0], vw[1], "wipe", 10)]
    write("shape_frame", clip("Blue: the frame. Red: mask inside it", scenes, dict(vals=[f"{val[k]:.1f}x", f"{val[gk]:.1f}x"], unit="as dense in the frame as overall"), ("ONE MASK", "ANOTHER MASK")))


if __name__ == "__main__":
    lamella(); vesicles()
