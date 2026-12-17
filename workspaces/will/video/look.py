"""The look shared by the video clips (clips.py), from shared/video/frame.md (17 Dec): cream page, the tool's font (Inter, from
shared/app/mask_inbox/web/inter.woff2), green/amber/red for results only, OURS and OTHER for charts, ERROR for the error map, and frame.md's ease. Frames are drawn with Pillow and piped to ffmpeg, 1920x1080 at 30 fps."""
import os, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = f"{REPO}/data/_work/video/clips"; os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1920, 1080, 30

PAGE, INK, TEXT, SUBTLE, LINE = (247, 245, 239), (26, 26, 24), (26, 26, 24), (82, 82, 82), (220, 215, 201)
GREEN, RED, AMBER = (79, 138, 58), (192, 69, 47), (217, 161, 43)   # results only (accept, reject, review)
AMBER_TEXT = (154, 107, 12)                                        # the review amber as a big number or words
OURS, OTHER, ERROR = (59, 80, 41), (181, 170, 143), (232, 33, 39)  # charts, and the error map
OTHER_TEXT, ACCENT = (107, 95, 69), (191, 136, 44)                 # what we compare with, as words; one highlight at most
GREY, GREY_FILL = (200, 193, 177), (240, 237, 228)
SHADOW = (60, 45, 20)  # frame.md: 0 14px 44px rgba(60,45,20,.20)
CLASSES = {1: (245, 166, 35), 2: (46, 158, 79), 3: (229, 56, 59), 4: (242, 210, 27)}  # platinum, lamella, crack, vacuum (colours.js)
ONE = (40, 184, 176)  # vesicle or tissue
DOUBT = [(255, 160, 150), (240, 78, 74), (170, 12, 24)]  # the error map, light to strong
STRATA = ["#3b5029", "#5d7c38", "#bf882c", "#8a5c30", "#402a19"]  # the logo's five bands


def _ttf():
    path = f"{OUT}/Inter.ttf"
    if not os.path.exists(path):
        from fontTools.ttLib import TTFont
        f = TTFont(f"{REPO}/shared/app/mask_inbox/web/inter.woff2"); f.flavor = None; f.save(path)
    return path


@functools.lru_cache(None)
def font(size, weight=500):
    f = ImageFont.truetype(_ttf(), int(size))
    try:
        f.set_variation_by_axes([min(max(size, 14), 32), weight])
    except Exception:
        pass
    return f


def text(d, xy, s, size, weight=500, fill=TEXT, anchor="la", alpha=1.0):
    if alpha <= 0.01: return  # a fade is faked by mixing with the page colour: unseen text must not be drawn at all, or it shows as page-coloured text over a picture
    fill = mix(PAGE, fill, alpha) if alpha < 1 else fill
    d.text(xy, s, font=font(size, weight), fill=fill, anchor=anchor)


def mix(a, b, t):
    t = float(np.clip(t, 0, 1)); return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def seg(t, a, b):
    """0 before a, 1 after b, eased in between (cubic in-out, frame.md)."""
    x = float(np.clip((t - a) / max(b - a, 1e-9), 0, 1)); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out(x):
    x = float(np.clip(x, 0, 1)); return 1 - (1 - x) ** 3


def page():
    return Image.new("RGB", (W, H), PAGE)


@functools.lru_cache(64)
def _shadow(w, h, r):
    pad = 60; m = Image.new("L", (w + 2 * pad, h + 2 * pad), 0)
    ImageDraw.Draw(m).rounded_rectangle((pad, pad + 14, pad + w, pad + h + 14), r, fill=51)
    return m.filter(ImageFilter.GaussianBlur(22)), pad


def card(canvas, img, xy, size=None, radius=18, alpha=1.0, shadow=True):
    """Paste an image as a card with rounded corners and the tool's soft shadow (--float)."""
    img = img if isinstance(img, Image.Image) else Image.fromarray(img)
    if size and img.size != tuple(size):
        img = img.resize(tuple(int(v) for v in size), Image.LANCZOS)
    w, h = img.size; x, y = int(xy[0]), int(xy[1])
    if shadow and alpha > 0:
        sh, pad = _shadow(w, h, radius)
        canvas.paste(Image.new("RGB", sh.size, SHADOW), (x - pad, y - pad), sh.point(lambda v: int(v * alpha)))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=int(255 * alpha))
    canvas.paste(img.convert("RGB"), (x, y), m)


def grey_u8(a, lo=1, hi=99.5, gamma=1.0):
    a = np.asarray(a, np.float32); l, h_ = np.percentile(a, [lo, hi])
    return (np.clip((a - l) / (h_ - l + 1e-9), 0, 1) ** gamma * 255).astype(np.uint8)


def overlay(gray, mask, colours, alpha=0.45, outline=False):
    """Grey image with label colours on top. colours: {value: rgb}."""
    rgb = np.repeat(gray[..., None], 3, -1).astype(np.float32)
    for v, c in colours.items():
        sel = mask == v
        if outline:
            import scipy.ndimage as ndi
            sel = sel & ~ndi.binary_erosion(sel, iterations=2)
            rgb[sel] = c
        else:
            rgb[sel] = rgb[sel] * (1 - alpha) + np.array(c, np.float32) * alpha
    return rgb.clip(0, 255).astype(np.uint8)


def chip(d, xy, s, size=26, fg=TEXT, bg=(255, 255, 255), border=LINE, pad=(14, 8), anchor="la"):
    f = font(size, 500); l, t, r, b = d.textbbox((0, 0), s, font=f); w, h = r - l + 2 * pad[0], size + 2 * pad[1]
    x, y = xy
    if anchor[0] == "m": x -= w / 2
    if anchor[0] == "r": x -= w
    d.rounded_rectangle((x, y, x + w, y + h), h / 2, fill=bg, outline=border, width=2)
    d.text((x + pad[0], y + pad[1] + size * 0.5), s, font=f, fill=fg, anchor="lm")
    return w, h


class Video:
    """for t, k in v: ... v.put(frame).  Writes OUT/<name>.mp4 and a still OUT/<name>.png of the frame at `still` seconds (default: the last)."""

    def __init__(self, name, seconds, still=None):
        self.name, self.n, self.still = name, int(round(seconds * FPS)), still
        self.path = f"{OUT}/{name}.mp4"
        self.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                                   "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "12", "-preset", "medium", "-movflags", "+faststart",
                                   self.path], stdin=subprocess.PIPE)
        self.k = 0

    def __iter__(self):
        for k in range(self.n):
            self.k = k; yield k / FPS, k

    def put(self, img):
        self.p.stdin.write(img.convert("RGB").tobytes())
        if (self.still is None and self.k == self.n - 1) or (self.still is not None and self.k == int(self.still * FPS)):
            img.save(f"{OUT}/{self.name}.png")

    def close(self):
        self.p.stdin.close(); self.p.wait(); print(self.path, f"{self.n / FPS:.1f} s")
