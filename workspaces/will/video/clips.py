# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pillow", "fonttools", "brotli", "qrcode", "cairosvg"]
# ///
"""Animated clips for the video script (docs/notes/2026-12-17-video-script.md), on a white page, from the team's real data and numbers.

usage: uv run clips.py [NAME ...]      (no name: all of them)
Output: data/_work/video/clips/<NAME>.mp4 and a still <NAME>.png (1920x1080, 30 fps). Not in git; they leave this workstation only with Will's yes.
Names start with the row of the timeline in docs/notes/2026-12-17-video-production-plan.md. Lamella pictures use dev images only.
No captions are burnt in except small labels on things (mask names, axis numbers): the voice says the rest, and Fred can add titles in the edit.
"""
import sys, os, csv, json, functools, datetime as dt
import numpy as np, tifffile, scipy.ndimage as ndi
from PIL import Image, ImageDraw
from look import *  # noqa: F403

FIB = f"{REPO}/data/fibsem"
ROWS = {r["image_id"]: r for r in csv.DictReader(open(f"{FIB}/data.csv"))}
KEY = {r["image_id"]: r for r in csv.DictReader(open(f"{FIB}/key.csv"))}
DEV = set(json.load(open(f"{REPO}/shared/splits/lamella_split.json"))["dev"])
CLIPS = {}
SHOW = {k: CLASSES[k] for k in (1, 2, 3)}  # platinum, lamella, crack; vacuum is left uncoloured (yellow on black turns olive)


def clip(f):
    CLIPS[f.__name__.removeprefix("c_")] = f; return f


def lamella(i):
    assert i in DEV, f"{i} is a holdout image: use dev images only"
    r = ROWS[i]; im = tifffile.imread(f"{FIB}/{r['image']}")
    ms = {k: tifffile.imread(f"{FIB}/{r['label_' + k]}") for k in "ABCD"}
    return grey_u8(im, 0.5, 99.7), ms, [k for k in "ABCD" if KEY[i][k] == "proofread"][0]


@functools.lru_cache(8)
def movie(name, box):
    """The frames of one of Will's 3D shots (beauty.py, cream page), fitted into box, for use as a moving picture inside a clip."""
    import subprocess
    path = f"{REPO}/data/_work/video/{name}.mp4"; w, h = box
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3); return [Image.fromarray(f) for f in a]


def cand3d(case):
    """3D pictures of every candidate mask of one volume (cand3d.py), without the label."""
    import glob
    return [Image.open(f).convert("RGB") for f in sorted(glob.glob(f"{REPO}/data/_work/video/cand3d/{case}_*.png")) if not f.endswith("_label.png")]


def fit(size, box):
    w, h = size; s = min(box[0] / w, box[1] / h); return int(w * s), int(h * s)


# ---------------------------------------------------------------- part 1
@clip
def c_1c_four_masks():
    """One lamella image; its four masks flick over it, one after the other; then all four side by side. They look the same: that is the point."""
    g, ms, pr = lamella("img_0146")
    base = Image.fromarray(g); ov = {k: Image.fromarray(overlay(g, ms[k], SHOW, 0.42)) for k in "ABCD"}
    cw, ch = 1380, 920; x0, y0 = (W - cw) // 2, (H - ch) // 2
    thumbs = {k: ov[k].resize((420, 280), Image.LANCZOS) for k in "ABCD"}
    v = Video("1c_four_masks", 11.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        grid = seg(t, 7.6, 8.6)
        if grid < 1:
            k = int((t - 1.6) // 1.4) if t >= 1.6 else -1
            img = base if k < 0 or k > 3 else ov["ABCD"[k]]
            a = ease_out(t / 0.8)
            sc = 1 - 0.55 * grid; w_, h_ = int(cw * sc), int(ch * sc)
            card(c, img, ((W - w_) // 2, (H - h_) // 2 + int(10 * (1 - a))), (w_, h_), alpha=a * (1 - grid))
            if 0 <= k <= 3 and grid == 0:
                chip(d, (x0 + 24, y0 + 24), f"Mask {'ABCD'[k]}", 30)
        if grid > 0:
            for n, k in enumerate("ABCD"):
                a = seg(t, 7.6 + n * 0.12, 8.4 + n * 0.12)
                x = 60 + n * (420 + 40) + 0; y = 380 + int(30 * (1 - a))
                card(c, thumbs[k], (x, y), alpha=a)
                text(d, (x + 210, y + 310), f"Mask {k}", 30, 500, TEXT, "ma", alpha=a)
                text(d, (x + 210, y - 60), "?", 64, 600, SUBTLE, "ma", alpha=seg(t, 9.0 + n * 0.15, 9.5 + n * 0.15))
        v.put(c)
    v.close()


@clip
def c_1c_four_masks_reveal():
    """The same four masks, then the one a person corrected is marked (for part 4, or the answer to part 1)."""
    g, ms, pr = lamella("img_0146")
    thumbs = {k: Image.fromarray(overlay(g, ms[k], SHOW, 0.42)).resize((420, 280), Image.LANCZOS) for k in "ABCD"}
    v = Video("1c_four_masks_reveal", 5.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c); r = seg(t, 1.0, 1.8)
        for n, k in enumerate("ABCD"):
            x, y = 60 + n * 460, 380; win = k == pr
            card(c, thumbs[k], (x, y), alpha=1 if win else 1 - 0.65 * r)
            if win and r > 0:
                d.rounded_rectangle((x - 8, y - 8, x + 428, y + 288), 20, outline=mix(PAGE, OTHER_TEXT, r), width=6)
            text(d, (x + 210, y + 310), f"Mask {k}", 30, 500, TEXT, "ma", alpha=1 if win else 1 - 0.6 * r)
            if win:
                text(d, (x + 210, y + 356), "corrected by a person", 28, 500, OTHER_TEXT, "ma", alpha=r)
            else:
                text(d, (x + 210, y + 356), "a model", 28, 400, SUBTLE, "ma", alpha=r)
        v.put(c)
    v.close()


def vesicle_slice():
    base = f"{REPO}/data/cryoet/CryoET_Synaptic_Vesicle"; case = "CryoET020"
    img = tifffile.imread(f"{base}/image/{case}.tiff").astype(np.float32); gt = tifffile.imread(f"{base}/sample_groundtruth/{case}_gt.tiff") > 0
    z = int(np.argmax(gt.sum((1, 2)))); sl = ndi.gaussian_filter(img[z - 3:z + 4].mean(0), 1.2)
    return grey_u8(sl, 1, 99.5), gt[z]


def placenta_slice():
    base = f"{REPO}/data/placenta/Hackathon"; case = "WL011"
    img = tifffile.imread(f"{base}/image/{case}.tif").astype(np.float32); gt = tifffile.imread(f"{base}/sample_groundtruth/{case}_gt.tif") > 0
    z = img.shape[0] // 2
    return grey_u8(ndi.gaussian_filter(img[z], 0.7), 1, 99.5), gt[z]


@clip
def c_1c_three_datasets():
    """The lamella moves left; a slice of brain tissue (cryo-ET, vesicles) and of placenta (X-ray) come in beside it, each with its label."""
    g, ms, pr = lamella("img_0146")
    lam = Image.fromarray(overlay(g, ms[pr], SHOW, 0.42)); box3 = (560, 420)
    items = [(lam, None, "Lamella", "FIB-SEM, 2D"), (None, movie("beauty_vesicles_page", box3), "Brain tissue, vesicles", "cryo-ET, 3D"),
             (None, movie("beauty_placenta_page", box3), "Placenta", "X-ray, 3D")]
    v = Video("1c_three_datasets", 7.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        for n, (im, film, name, kind) in enumerate(items):
            if film is not None: im = film[min(v.k, len(film) - 1)]
            box = (560, 560); w_, h_ = fit(im.size, box)
            x = 60 + n * 620 + (560 - w_) // 2; y = 220 + (560 - h_) // 2
            if n == 0:
                big = fit(im.size, (1380, 920)); s = seg(t, 0.3, 1.6)
                ww, hh = int(big[0] + (w_ - big[0]) * s), int(big[1] + (h_ - big[1]) * s)
                xx, yy = int((W - big[0]) / 2 + (x - (W - big[0]) / 2) * s), int((H - big[1]) / 2 + (y - (H - big[1]) / 2) * s)
                card(c, im, (xx, yy), (ww, hh)); a = seg(t, 1.4, 2.0)
            else:
                a = seg(t, 1.2 + 0.5 * n, 2.0 + 0.5 * n)
                card(c, im, (x + int(60 * (1 - a)), y), (w_, h_), alpha=a)
            text(d, (60 + n * 620 + 280, 820), name, 34, 600, INK, "ma", alpha=a)
            text(d, (60 + n * 620 + 280, 868), kind, 28, 400, SUBTLE, "ma", alpha=a)
        v.put(c)
    v.close()


# ---------------------------------------------------------------- part 2
LIT = {"render-and-compare": "Does it fit the image?", "topology-counts": "Is it physically possible?", "consensus-agreement": "Do the other masks back it up?"}
# the first two sources of each in techniques.json, in small type under each question (the script: "each with its paper in small type")
CITE = {"render-and-compare": "Culley et al. 2018 · Xia et al. 2020", "topology-counts": "Clough et al. 2019 · Hu et al. 2019",
        "consensus-agreement": "Bouix et al. 2007 · Lampert et al. 2016"}


def wrap(s, f, width, d):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        nxt = (cur + " " + w_).strip()
        if d.textlength(nxt, font=f) <= width: cur = nxt
        else: lines.append(cur); cur = w_
    return lines + [cur]


@clip
def c_2a_techniques():
    """A wall of the 40 published techniques we went through (techniques.json), and our own network. Most go grey; three stay and move to the middle as the three questions."""
    T = json.load(open(f"{REPO}/shared/explorer/web/techniques.json"))["techniques"]
    cards = [(x["id"], x["name"], x["family"]) for x in T] + [("ours-nn", "Our own neural network", "Built by us, 16 Dec")]
    cols, cw, ch, gx, gy = 7, 240, 128, 18, 18
    rows_ = (len(cards) + cols - 1) // cols
    X0 = (W - (cols * cw + (cols - 1) * gx)) // 2; Y0 = (H - (rows_ * ch + (rows_ - 1) * gy)) // 2
    lit = [next(i for i, c_ in enumerate(cards) if c_[0] == k) for k in LIT]
    order = np.random.default_rng(4).permutation(len(cards))
    v = Video("2a_techniques", 11.0)
    dummy = ImageDraw.Draw(page()); f_name = font(19, 500)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        move = seg(t, 6.4, 7.6)
        for i, (id_, name, fam) in enumerate(cards):
            r, q = divmod(i, cols); x, y = X0 + q * (cw + gx), Y0 + r * (ch + gy)
            appear = seg(t, 0.1 + 0.035 * order[i], 0.5 + 0.035 * order[i])
            grey = 0 if i in lit else seg(t, 3.2 + 0.03 * order[i], 3.8 + 0.03 * order[i])
            if i in lit:
                j = lit.index(i); tw, th = 560, 230; tx, ty = (W - 3 * tw - 2 * 40) // 2 + j * (tw + 40), 400
                x, y = x + (tx - x) * move, y + (ty - y) * move; w_, h_ = cw + (tw - cw) * move, ch + (th - ch) * move
            else:
                w_, h_ = cw, ch
                if move > 0: appear *= 1 - move
            if appear <= 0: continue
            border = mix(PAGE, mix(OURS, LINE, grey) if i in lit or grey < 1 else LINE, appear)
            fill = mix(PAGE, mix((255, 255, 255), GREY_FILL, grey), appear)
            if id_ == "ours-nn":
                border = mix(PAGE, mix(ACCENT, LINE, grey), appear)
            d.rounded_rectangle((x, y + 8 * (1 - appear), x + w_, y + h_ + 8 * (1 - appear)), 12, fill=fill, outline=border, width=3 if (i in lit and move > 0) else 2)
            ink = mix(PAGE, mix(INK, GREY, grey), appear); sub = mix(PAGE, mix(SUBTLE, (205, 205, 205), grey), appear)
            if i in lit and move > 0.5:
                a = seg(move, 0.5, 1)
                text(d, (x + w_ / 2, y + 66), LIT[id_], 34, 600, mix(PAGE, OURS, a), "ma")
                for n, ln in enumerate(wrap(name, font(24, 400), w_ - 60, d)):
                    text(d, (x + w_ / 2, y + 140 + n * 32), ln, 24, 400, mix(PAGE, SUBTLE, a), "ma")
                text(d, (x + w_ / 2, y + h_ + 22), CITE[id_], 22, 400, mix(PAGE, SUBTLE, seg(t, 8.0, 8.8)), "ma")
                continue
            if i in lit and move > 0: ink = mix(PAGE, ink, 1 - 2 * move); sub = mix(PAGE, sub, 1 - 2 * move)
            for n, ln in enumerate(wrap(name, f_name, cw - 28, dummy)[:3]):
                d.text((x + 14, y + 14 + n * 24), ln, font=f_name, fill=ink)
            d.text((x + 14, y + h_ - 30), fam if len(fam) < 26 else fam[:24] + "…", font=font(15, 400), fill=sub)
        if move == 0:
            text(d, (W / 2, Y0 - 70), f"{len(cards) - 1} published techniques, and our own network", 34, 500, SUBTLE, "ma", alpha=seg(t, 0.4, 1.2) * (1 - seg(t, 5.8, 6.4)))
        v.put(c)
    v.close()


@clip
def c_2a_experiments_timeline():
    """Every experiment in the team's log (Results tab) as a dot over the three days, appearing at the time it was logged."""
    E = json.load(open(f"{REPO}/shared/explorer/web/results/experiments.json"))["experiments"]
    t0 = dt.datetime(2026, 12, 15)
    hrs = lambda x: (dt.datetime.fromisoformat(f"{x['date']}T{x['time']}") - t0).total_seconds() / 3600
    rng = np.random.default_rng(7); rows_ = {"kept": 0, "dropped": 1}
    pts = sorted([(hrs(x), x["status"] if x["status"] in rows_ else "other", rng.uniform(-1, 1)) for x in E])
    hmin, hmax = 7, 62; X0, X1 = 360, 1820; Y = {"kept": 420, "other": 600, "dropped": 760}
    col = {"kept": OURS, "dropped": OTHER, "other": (222, 216, 202)}; rad = {"kept": 11, "dropped": 11, "other": 6}
    v = Video("2a_experiments_timeline", 9.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c); now = hmin + (hmax - hmin) * seg(t, 0.6, 7.2)
        for day, lab in enumerate(("15 Dec", "16 Dec", "17 Dec")):
            xd = X0 + (24 * day - hmin) / (hmax - hmin) * (X1 - X0)
            if day: d.line((xd, 300, xd, 860), fill=LINE, width=2)
            text(d, (max(xd + 12 * (X1 - X0) / (hmax - hmin), X0 + 140), 890), lab, 28, 500, SUBTLE, "ma")
        x_now = X0 + (now - hmin) / (hmax - hmin) * (X1 - X0)
        d.line((x_now, 300, x_now, 860), fill=mix(PAGE, OURS, 0.35 * (1 - seg(t, 7.2, 7.8))), width=2)
        n = {"kept": 0, "dropped": 0, "other": 0}
        for h_, s, j in pts:
            if h_ > now: break
            a = min(1.0, (now - h_) / 1.2 + 0.25); n[s] += 1
            x = X0 + (h_ - hmin) / (hmax - hmin) * (X1 - X0); y = Y[s] + j * (55 if s != "other" else 40); r = rad[s] * (0.6 + 0.4 * a)
            d.ellipse((x - r, y - r, x + r, y + r), fill=mix(PAGE, col[s], a), outline=PAGE, width=2)
        text(d, (X0 - 40, Y["kept"]), f"{n['kept']} kept", 36, 600, INK, "rm")
        text(d, (X0 - 40, Y["dropped"]), f"{n['dropped']} dropped", 36, 600, INK, "rm")
        text(d, (X0 - 40, Y["other"]), "notes", 28, 400, SUBTLE, "rm")
        tot = sum(n.values())
        text(d, (X0, 150), f"{tot} experiments in three days", 56, 600, INK)
        v.put(c)
    v.close()


@clip
def c_2a_one_piece():
    """The physical rule: a lamella is one slab. The corrected mask is one piece; a model's mask (img_0023, D) has loose bits, which light up."""
    g, ms, pr = lamella("img_0023"); bad = "D"
    def pieces(m):
        lab, n = ndi.label(m == 2); s = np.bincount(lab.ravel()); s[0] = 0; return lab, int(np.argmax(s))
    lab, big = pieces(ms[bad]); loose = (lab > 0) & (lab != big)
    ys, xs = np.nonzero(loose); cy, cx = int(np.median(ys)), int(np.median(xs))
    left = Image.fromarray(overlay(g, ms[pr], {2: CLASSES[2]}, 0.5)); right_base = overlay(g, ms[bad], {2: CLASSES[2]}, 0.5)
    ring = ndi.binary_dilation(loose, iterations=6) & ~ndi.binary_dilation(loose, iterations=2)
    box = fit(left.size, (840, 560)); X = [(W // 2 - box[0] - 30), W // 2 + 30]; Y0 = 250
    sx = box[0] / g.shape[1]
    v = Video("2a_one_piece", 7.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c); hi = seg(t, 2.0, 2.8); pulse = 0.5 + 0.5 * np.cos(2 * np.pi * max(t - 2.8, 0) / 1.2)
        rb = right_base.copy().astype(np.float32)
        rb[loose] = rb[loose] * (1 - hi) + np.array(ERROR) * hi
        rb[ring] = rb[ring] * (1 - hi * (0.4 + 0.6 * pulse)) + np.array(ERROR) * hi * (0.4 + 0.6 * pulse)
        a0, a1 = seg(t, 0, 0.6), seg(t, 0.3, 0.9)
        card(c, left, (X[0], Y0), box, alpha=a0); card(c, Image.fromarray(rb.astype(np.uint8)), (X[1], Y0), box, alpha=a1)
        text(d, (X[0] + box[0] / 2, Y0 + box[1] + 30), "One piece", 36, 600, mix(PAGE, GREEN, seg(t, 3.2, 3.8)), "ma")
        text(d, (X[0] + box[0] / 2, Y0 + box[1] + 80), "corrected by a person", 28, 400, SUBTLE, "ma", alpha=a0)
        text(d, (X[1] + box[0] / 2, Y0 + box[1] + 30), f"{int(loose.sum()):,} pixels broken off", 36, 600, mix(PAGE, ERROR, hi), "ma")
        text(d, (X[1] + box[0] / 2, Y0 + box[1] + 80), "a model", 28, 400, SUBTLE, "ma", alpha=a1)
        text(d, (W / 2, 120), "A lamella is one solid slab", 48, 600, INK, "ma", alpha=seg(t, 0.4, 1.0))
        v.put(c)
    v.close()


@clip
def c_2b_error_map():
    """Judge v7's map of where a model's mask is probably wrong (img_0146, mask B), and then where it really was wrong, from the corrected mask."""
    sys.path.insert(0, f"{REPO}/shared/app")
    from mask_inbox.judge.v7 import judge
    r = ROWS["img_0146"]; g, ms, pr = lamella("img_0146"); im = tifffile.imread(f"{FIB}/{r['image']}")
    out = judge(im, [ms[k] for k in "ABCD"], "lamella"); k = "B"
    mp = np.asarray(out["masks"]["ABCD".index(k)]["map"], np.float32); wrong = ms[k] != ms[pr]
    base = overlay(g, ms[k], SHOW, 0.30).astype(np.float32)
    lvl = np.clip((mp - 0.5) / 0.5, 0, 1); dc = np.array(DOUBT, np.float32)
    mcol = np.where((lvl < .5)[..., None], dc[0] + (dc[1] - dc[0]) * (lvl * 2)[..., None], dc[1] + (dc[2] - dc[1]) * ((lvl - .5) * 2)[..., None])
    on = (mp > 0.5)
    truth_ring = ndi.binary_dilation(wrong, iterations=3) & ~wrong
    ys, xs = np.nonzero(on); cy, cx = int(np.median(ys)), int(np.median(xs))
    v = Video("2b_error_map", 9.0, still=5.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c); a = seg(t, 1.0, 2.6); b = seg(t, 5.6, 6.4)
        f = base.copy(); f[on] = f[on] * (1 - 0.85 * a) + mcol[on] * 0.85 * a
        f[truth_ring] = f[truth_ring] * (1 - b) + np.array(OTHER_TEXT) * b
        img = Image.fromarray(f.clip(0, 255).astype(np.uint8))
        z = 1 + 1.4 * seg(t, 2.8, 4.6)  # zoom towards the marked place
        cw_, ch_ = g.shape[1] / z, g.shape[0] / z
        l = np.clip(cx - cw_ / 2, 0, g.shape[1] - cw_); tp = np.clip(cy - ch_ / 2, 0, g.shape[0] - ch_)
        img = img.crop((int(l), int(tp), int(l + cw_), int(tp + ch_)))
        box = (1380, 920); card(c, img, ((W - box[0]) // 2, 60), box)
        if a > 0.5 and b < 0.5:
            chip(d, ((W - box[0]) // 2 + 24, 84), "Probably wrong here", 28, fg=DOUBT[2])
        if b > 0.5:
            chip(d, ((W - box[0]) // 2 + 24, 84), "Really wrong (corrected mask)", 28, fg=OTHER_TEXT)
        v.put(c)
    v.close()
    print(f"map>0.5 covers {int(on.sum())} px, of them truly wrong {int((on & wrong).sum())}; truly wrong {int(wrong.sum())}")


# ---------------------------------------------------------------- part 4
@clip
def c_4a_tiny_diff():
    """A model's mask and the corrected one on top of each other: they look the same, until we zoom in to where the few different pixels are."""
    g, ms, pr = lamella("img_0146"); k = "C"
    diff = ms[k] != ms[pr]; same = 1 - diff.mean()
    dens = ndi.uniform_filter(diff.astype(np.float32), 61); cy, cx = np.unravel_index(np.argmax(dens), dens.shape)
    base = overlay(g, ms[pr], SHOW, 0.42).astype(np.float32)
    v = Video("4a_tiny_diff", 9.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        z = 1 + 5 * seg(t, 2.0, 5.5) ** 1.4; red = seg(t, 4.6, 5.6)
        cw_, ch_ = g.shape[1] / z, g.shape[0] / z
        l = np.clip(cx - cw_ / 2, 0, g.shape[1] - cw_); tp = np.clip(cy - ch_ / 2, 0, g.shape[0] - ch_)
        f = base.copy(); f[diff] = f[diff] * (1 - red) + np.array(ERROR) * red
        img = Image.fromarray(f.clip(0, 255).astype(np.uint8)).crop((int(l), int(tp), int(np.ceil(l + cw_)), int(np.ceil(tp + ch_))))
        img = img.resize((1380, 920), Image.LANCZOS)
        card(c, img, ((W - 1380) // 2, 40))
        if t > 0.6:
            text(d, (W / 2, 1000), f"{same * 100:.1f}% of pixels the same", 40, 600, INK, "ma", alpha=seg(t, 0.6, 1.2) * (1 - red))
            text(d, (W / 2, 1000), f"{int(diff.sum()):,} pixels different, of {diff.size:,}", 40, 600, ERROR, "ma", alpha=red)
        v.put(c)
    v.close()


def tiles(d, x, y, states, size=30, gap=8, per_row=37, a=1.0):
    col = {"pick": OURS, "miss": (225, 225, 225), "acc": GREEN, "bad": RED, "rev": (225, 225, 225), "rej": (120, 120, 120)}
    for n, s in enumerate(states):
        r, q = divmod(n, per_row); xx, yy = x + q * (size + gap), y + r * (size + gap)
        d.rounded_rectangle((xx, yy, xx + size, yy + size), 6, fill=mix(PAGE, col[s], a))


@clip
def c_4a_68_vs_25():
    """The 37 held-back lamella images: the corrected mask is put first in 25 (68%); guessing gets 25%. Per milling sequence 65% (43 to 85%)."""
    rng = np.random.default_rng(1); hits = np.array([1] * 25 + [0] * 12); rng.shuffle(hits)
    v = Video("4a_68_vs_25", 8.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        k = int(37 * seg(t, 0.5, 3.0)); st = ["pick" if hits[n] else "miss" for n in range(k)]
        tiles(d, (W - (37 * 38 - 8)) // 2, 260, st, 30, 8)
        shown = int(hits[:k].sum())
        text(d, (W / 2, 330), f"{shown} of 37 held-back images", 34, 500, SUBTLE, "ma", alpha=seg(t, 0.5, 1.0))
        p = seg(t, 3.0, 4.2); q = seg(t, 4.6, 5.4)
        bw = 1200; X = (W - bw) // 2
        for row, (lab, val, colr, a) in enumerate((("Grounded", 67.6 * p, OURS, seg(t, 3.0, 3.4)), ("Guessing", 25.0, OTHER, q))):
            yy = 520 + row * 170
            text(d, (X, yy - 54), lab, 34, 600, INK, alpha=a)
            d.rounded_rectangle((X, yy, X + bw, yy + 64), 12, fill=mix(PAGE, GREY_FILL, a))
            if val > 0: d.rounded_rectangle((X, yy, X + bw * val / 100, yy + 64), 12, fill=mix(PAGE, colr, a))
            text(d, (X + bw + 30, yy + 32), f"{round(val)}%", 56, 600, mix(PAGE, colr, a), "lm")
        text(d, (W / 2, 950), "Corrected mask put first", 28, 400, SUBTLE, "ma", alpha=seg(t, 5.6, 6.2))
        v.put(c)
    v.close()


@clip
def c_4b_dial():
    """How careful: cautious, balanced, lenient on the 37 held-back images (3 model masks each). Accepted (green) and accepted but bad (red)."""
    modes = [("Cautious", 19, 0, 12, 6), ("Balanced", 26, 1, 5, 6), ("Lenient", 28, 2, 3, 6)]
    v = Video("4b_dial", 10.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        pos = seg(t, 2.5, 3.5) + seg(t, 5.5, 6.5)  # 0, 1, 2
        m = int(round(pos)); X0 = 240
        # the switch
        sx, sy, sw = (W - 900) // 2, 140, 900
        d.rounded_rectangle((sx, sy, sx + sw, sy + 80), 40, fill=GREY_FILL)
        kx = sx + 6 + pos * (sw / 3); d.rounded_rectangle((kx, sy + 6, kx + sw / 3 - 12, sy + 74), 34, fill=(255, 255, 255), outline=LINE, width=2)
        for n, (name, *_r) in enumerate(modes):
            text(d, (sx + sw / 6 + n * sw / 3, sy + 40), name, 32, 600 if n == m else 500, INK if n == m else SUBTLE, "mm")
        # 37 tiles in the mode's state, crossfading between modes
        lo, hi = int(np.floor(pos)), int(np.ceil(pos)); f = pos - lo
        def states(i):
            _, acc, bad, rev, rej = modes[i]; return ["bad"] * bad + ["acc"] * (acc - bad) + ["rev"] * rev + ["rej"] * rej
        s0, s1 = states(lo), states(hi)
        size, gap, per = 56, 12, 37 // 1
        X = (W - (19 * (size + gap) - gap)) // 2
        for n in range(37):
            r, q = divmod(n, 19); xx, yy = X + q * (size + gap), 380 + r * (size + gap)
            col = {"acc": GREEN, "bad": RED, "rev": (222, 222, 222), "rej": (120, 120, 120)}
            cc = mix(col[s0[n]], col[s1[n]], f)
            d.rounded_rectangle((xx, yy, xx + size, yy + size), 10, fill=mix(PAGE, cc, seg(t, 0.2 + n * 0.02, 0.6 + n * 0.02)))
        _, acc, bad, rev, rej = modes[m]
        for n, (lab, val, colr) in enumerate(((f"accepted", acc, GREEN), ("of them bad", bad, RED), ("to a person", rev, (150, 150, 150)), ("sent back", rej, (90, 90, 90)))):
            xx = (W - 4 * 340) // 2 + n * 340 + 170
            text(d, (xx, 640), str(val), 88, 600, colr, "ma", alpha=seg(t, 1.0, 1.6))
            text(d, (xx, 750), lab, 30, 500, SUBTLE, "ma", alpha=seg(t, 1.0, 1.6))
        text(d, (W / 2, 900), "37 held-back lamella images", 26, 400, SUBTLE, "ma", alpha=seg(t, 1.2, 1.8))
        v.put(c)
    v.close()


@clip
def c_4c_retrain():
    """Closed loop on lamella (shared/night2/out_closed_loop_lamella_curve.md, 5 folds x 5 seeds): error of a retrained model on held-out
    sequences after correcting K images, chosen by the judge (worst + diverse) or at random. Start 5.53% at K = 0."""
    K = [0, 10, 15, 20]; judge_ = [5.53, 3.05, 3.06, 2.99]; rand = [5.53, 3.75, 3.58, 3.46]
    X0, X1, Y0, Y1 = 330, 1640, 220, 860; ymin, ymax = 2.5, 6.0
    px = lambda k: X0 + k / 20 * (X1 - X0); py = lambda e: Y1 - (e - ymin) / (ymax - ymin) * (Y1 - Y0)
    def path(ks, es, frac):
        pts = [(px(k), py(e)) for k, e in zip(ks, es)]; total = sum(np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])); out = [pts[0]]; left = frac * total
        for a, b in zip(pts, pts[1:]):
            L = np.hypot(b[0] - a[0], b[1] - a[1])
            if left >= L: out.append(b); left -= L
            else: out.append((a[0] + (b[0] - a[0]) * left / L, a[1] + (b[1] - a[1]) * left / L)); break
        return out
    v = Video("4c_retrain", 9.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c); ax = seg(t, 0, 0.8)
        for e in (3, 4, 5, 6):
            d.line((X0, py(e), X1, py(e)), fill=mix(PAGE, LINE, ax), width=2); text(d, (X0 - 24, py(e)), f"{e}%", 28, 400, SUBTLE, "rm", alpha=ax)
        for k in K:
            text(d, (px(k), Y1 + 24), str(k), 28, 400, SUBTLE, "ma", alpha=ax)
        text(d, ((X0 + X1) / 2, Y1 + 76), "images corrected by a person, then the model retrained", 30, 500, SUBTLE, "ma", alpha=ax)
        text(d, (X0 - 24, Y0 - 70), "Model's error on unseen images", 30, 500, SUBTLE, "la", alpha=ax)
        for es, colr, lab, t0_ in ((rand, OTHER, "10 random images", 1.0), (judge_, OURS, "10 the judge chose", 3.0)):
            fr = seg(t, t0_, t0_ + 1.8)
            if fr <= 0: continue
            pts = path(K, es, fr); d.line(pts, fill=colr, width=8, joint="curve")
            for k, e in zip(K, es):
                if px(k) <= pts[-1][0] + 1: d.ellipse((px(k) - 10, py(e) - 10, px(k) + 10, py(e) + 10), fill=colr)
            if fr >= 1:
                a = seg(t, t0_ + 1.8, t0_ + 2.3); yy = py(es[1])
                lbl = "3.1%" if colr == OURS else "3.8%"  # 3.05 and 3.75, as the script rounds them
                text(d, (px(10) + 24, yy + (26 if colr == OURS else -70)), f"{lbl}  {lab}", 34, 600, mix(PAGE, colr, a), "la")
        text(d, (px(0) + 20, py(5.53) - 50), "5.5%", 40, 600, INK, "la", alpha=seg(t, 0.6, 1.0))
        v.put(c)
    v.close()


# ---------------------------------------------------------------- part 5
@clip
def c_5c_end_card():
    """Logo, the browser demo link and its QR code. The repository link waits until it is public."""
    import cairosvg, qrcode, io
    url = "try-grounded.vercel.app"
    logo = Image.open(io.BytesIO(cairosvg.svg2png(url=f"{REPO}/shared/app/mask_inbox/web/logo.svg", output_width=1000))).convert("RGBA")
    q = qrcode.QRCode(border=1, box_size=12); q.add_data("https://" + url); q.make(fit=True); qr = q.make_image(fill_color=(20, 20, 20), back_color="white").convert("RGB").resize((300, 300), Image.NEAREST)
    v = Video("5c_end_card", 6.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c); a = seg(t, 0.2, 1.0)
        lw, lh = logo.size; l2 = logo.copy(); l2.putalpha(l2.getchannel("A").point(lambda p: int(p * a)))
        c.paste(l2, ((W - lw) // 2, 300 + int(20 * (1 - a))), l2)
        text(d, (W / 2, 560), "Segmentation quality without ground truth", 40, 500, SUBTLE, "ma", alpha=seg(t, 0.8, 1.5))
        b = seg(t, 1.6, 2.3)
        card(c, qr, ((W - 300) // 2 - 260, 690), alpha=b, radius=8)
        text(d, ((W - 300) // 2 + 90, 790), "Try it in your browser", 32, 500, SUBTLE, "la", alpha=b)
        text(d, ((W - 300) // 2 + 90, 838), url, 44, 600, OURS, "la", alpha=b)
        v.put(c)
    v.close()


@clip
def c_2a_dropped():
    """What we tried and dropped, on the lamellae (Will's draft lines in the script note). Share of images where the corrected mask comes first.
    Sources: techniques.json lamella_finding (voting 29-34%), E11 (SAM2 46%, plain image fit 57%), 15 Dec 17:00 (learned mix 64%, 8-15% on an unseen group)."""
    rows_ = [("Let the masks vote", 31.5, (29, 34), "29 to 34%"), ("Segment Anything (SAM2) judges", 46.2, None, "46%"),
             ("A learned mix of 32 signals", 64.0, None, "64%"), ("… on milling runs it had not seen", 11.5, (8, 15), "8 to 15%")]
    X, bw = 700, 1000; v = Video("2a_dropped", 11.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        luck = seg(t, 0.3, 1.0); xl = X + bw * 0.25
        d.line((xl, 210, xl, 900), fill=mix(PAGE, (120, 120, 120), luck), width=3)
        text(d, (xl, 190), "guessing: 25%", 28, 500, SUBTLE, "ms", alpha=luck)
        for n, (lab, val, rng_, s_) in enumerate(rows_):
            y = 250 + n * 150 + (40 if n == 3 else 0); a = seg(t, 0.8 + n * 1.6, 1.4 + n * 1.6); g = seg(t, 1.6 + n * 1.6, 2.6 + n * 1.6)
            fail = n != 2 or t > 0.8 + 3 * 1.6
            colr = mix(OURS, OTHER, seg(t, 2.8 + n * 1.6, 3.4 + n * 1.6)) if n != 2 else mix(OURS, OTHER, seg(t, 7.0, 7.6))
            text(d, (X - 40, y + 32), lab, 34, 500, INK if n != 3 else SUBTLE, "rm", alpha=a)
            d.rounded_rectangle((X, y, X + bw, y + 64), 12, fill=mix(PAGE, GREY_FILL, a))
            if g > 0: d.rounded_rectangle((X, y, X + bw * val / 100 * g, y + 64), 12, fill=mix(PAGE, colr, a))
            if g > 0:
                tx = X + bw * val / 100 * g + 12; tw_ = d.textlength(s_, font=font(36, 600))
                d.rectangle((tx, y + 8, tx + tw_ + 16, y + 56), fill=GREY_FILL if a > 0.99 else mix(PAGE, GREY_FILL, a))
                text(d, (tx + 8, y + 32), s_, 36, 600, mix(PAGE, colr, seg(g, 0.8, 1)), "lm")
        text(d, (W / 2, 990), "Lamella: corrected mask put first", 26, 400, SUBTLE, "ma", alpha=seg(t, 8.4, 9.0))
        v.put(c)
    v.close()


@clip
def c_4b_3d_order():
    """3D: how well judge v7 orders the given masks of each labelled volume (card.json): vesicles 0.98 (5 volumes, 8 masks each), placenta 0.96 (2 volumes, 10 masks)."""
    items = [(movie("beauty_vesicles_page", (700, 480)), "Brain tissue, vesicles", "0.98", "5 labelled volumes, 8 masks each"),
             (movie("beauty_placenta_page", (700, 480)), "Placenta", "0.96", "2 labelled volumes, 10 masks each")]
    v = Video("4b_3d_order", 7.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        for n, (film, name, val, sub) in enumerate(items):
            im = film[min(v.k + 60, len(film) - 1)]
            x = 200 + n * 820; a = seg(t, 0.2 + 0.4 * n, 0.9 + 0.4 * n); b = seg(t, 1.6 + 0.4 * n, 2.6 + 0.4 * n)
            card(c, im, (x, 180 + int(30 * (1 - a))), (700, 480 if n else 480), alpha=a)
            text(d, (x + 350, 700), name, 34, 600, INK, "ma", alpha=a)
            text(d, (x + 350, 760), f"{float(val) * b:.2f}", 96, 600, OURS, "ma", alpha=b)
            text(d, (x + 350, 880), sub, 28, 400, SUBTLE, "ma", alpha=b)
        text(d, (W / 2, 990), "Our order against the true order (1 = the same)", 26, 400, SUBTLE, "ma", alpha=seg(t, 3.2, 3.8))
        v.put(c)
    v.close()


def dev_verdicts():
    """Judge v7 on the 132 dev lamella images, with the 3 model masks only (what a lab would have). Cached."""
    path = f"{OUT}/dev_verdicts.json"
    if os.path.exists(path): return json.load(open(path))
    sys.path.insert(0, f"{REPO}/shared/app")
    from mask_inbox.judge.v7 import judge
    out = {}
    for i in sorted(DEV):
        r = ROWS[i]; im = tifffile.imread(f"{FIB}/{r['image']}")
        ks = [k for k in "ABCD" if KEY[i][k] != "proofread"]
        j = judge(im, [tifffile.imread(f"{FIB}/{r['label_' + k]}") for k in ks], "lamella")
        out[i] = {"verdict": j["verdict"]["balanced"], "top": max(m["rank_score"] for m in j["masks"])}
    json.dump(out, open(path, "w")); return out


@clip
def c_3_folder_sorted():
    """A folder of 132 lamella images (dev), each with 3 model masks, judged and sorted: accepted, to a person (worst first), sent back. Judge v7, balanced."""
    V = dev_verdicts(); ids = sorted(V)
    thumb = {}
    for i in ids:
        r = ROWS[i]; im = tifffile.imread(f"{FIB}/{r['image']}"); g = grey_u8(im[::8, ::8], 0.5, 99.7)
        thumb[i] = Image.fromarray(g).resize((72, 48), Image.LANCZOS).convert("RGB")
    groups = {"accept": [], "review": [], "reject": []}
    for i in ids: groups[V[i]["verdict"]].append(i)
    groups["review"].sort(key=lambda i: V[i]["top"])
    cols = {"accept": ("Accepted", GREEN, 90), "review": ("To a person, worst first", AMBER_TEXT, 980), "reject": ("Sent back", RED, 1560)}
    tw, th, gap = 72, 48, 7; start = {}
    for n, i in enumerate(ids):
        r, q = divmod(n, 16); start[i] = ((W - 16 * (tw + gap)) // 2 + q * (tw + gap), 240 + r * (th + gap))
    dest = {}
    for gname, lst in groups.items():
        per = {"accept": 10, "review": 6, "reject": 3}[gname]
        for n, i in enumerate(lst):
            r, q = divmod(n, per); dest[i] = (cols[gname][2] + q * (tw + gap), 230 + r * (th + gap))
    order = {i: n for n, i in enumerate(np.random.default_rng(2).permutation(ids))}
    v = Video("3_folder_sorted", 10.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        for gname, (lab, colr, x) in cols.items():
            a = seg(t, 2.6, 3.2); n_ = sum(1 for i in groups[gname] if seg(t, 3.0 + 0.03 * order[i], 3.6 + 0.03 * order[i]) >= 1)
            text(d, (x, 140), f"{lab}", 32, 600, colr, "la", alpha=a)
            text(d, (x, 186), f"{n_}", 30, 500, SUBTLE, "la", alpha=a)
        for i in ids:
            app = seg(t, 0.1 + 0.012 * order[i], 0.5 + 0.012 * order[i]); mv = ease_out((t - 3.0 - 0.03 * order[i]) / 0.8)
            if app <= 0: continue
            (x0, y0), (x1, y1) = start[i], dest[i]
            x, y = x0 + (x1 - x0) * mv, y0 + (y1 - y0) * mv
            if t < 3.0 and t > 1.2:  # judged: a quick tick of colour while it is looked at
                pass
            card(c, thumb[i], (x, y), radius=6, alpha=app, shadow=False)
            if mv >= 1:
                colr = cols[V[i]["verdict"]][1]; d.rounded_rectangle((x, y, x + tw - 1, y + th - 1), 6, outline=colr, width=3)
        v.put(c)
    v.close()

# ---------------------------------------------------------------- parts 1a, 1b, 5a, 5b (added 17 Dec, afternoon)
# Name captions under each face in the opening call. [?] each person: correct your own line, then `uv run clips.py 1a_captions`.
PEOPLE = [("Giorgia Riley", "PhD [subject], University of Oxford"), ("Fred Levy", "Physics, University of Manchester"),
          ("Will Talbott", "PhD, electron ptychography, University of Manchester"), ("Yoel Gal", "BSc Computer Science, University of Manchester")]


@clip
def c_1a_captions():
    """One transparent PNG per person (captions/<name>.png, 1000x150): name in bold, then degree and university, white on a soft dark pill,
    to lay over the bottom of each webcam window in the edit. Not a video: Fred fades them in."""
    os.makedirs(f"{OUT}/captions", exist_ok=True)
    for name, line in PEOPLE:
        f1, f2 = font(44, 650), font(30, 400)
        probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        w = int(max(probe.textlength(name, font=f1), probe.textlength(line, font=f2))) + 56
        im = Image.new("RGBA", (w, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, 149), 22, fill=(11, 11, 12, 170))
        d.text((28, 22), name, font=f1, fill=(255, 255, 255, 255))
        d.text((28, 84), line, font=f2, fill=(225, 225, 225, 255))
        path = f"{OUT}/captions/{name.split()[0].lower()}.png"; im.save(path); print(path, im.size)


def _logo(width):
    import cairosvg, io
    return Image.open(io.BytesIO(cairosvg.svg2png(url=f"{REPO}/shared/app/mask_inbox/web/logo.svg", output_width=width))).convert("RGBA")


def _paste_alpha(c, im, xy, a):
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda p: int(p * a))); c.paste(im, (int(xy[0]), int(xy[1])), im)


@clip
def c_1b_name_card():
    """After "we built Grounded": the logo, and what it does in one line. 4 s. Wait for the final name before using it."""
    logo = _logo(1000); lw, lh = logo.size
    v = Video("1b_name_card", 4.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c); a = seg(t, 0.1, 0.9)
        _paste_alpha(c, logo, ((W - lw) // 2, (H - lh) // 2 - 60 + int(20 * (1 - a))), a)
        text(d, (W / 2, (H + lh) // 2 + 10), "Checks segmentation masks when nobody has drawn the right answer", 38, 500, SUBTLE, "ma", alpha=seg(t, 0.9, 1.6))
        v.put(c)
    v.close()


@clip
def c_5a_loop():
    """The whole loop once more (part 5): microscope images, a model draws masks, Grounded judges and ranks them, a person answers A or B on the
    few it is unsure of, the corrected masks train a better model, and round again. Pictures from dev image img_0146."""
    g, ms, pr = lamella("img_0146"); mod = [k for k in "ABCD" if k != pr][0]
    ar = g.shape[1] / g.shape[0]; th = 170; tw = int(th * ar)
    img = Image.fromarray(g).resize((tw, th), Image.LANCZOS)
    msk = Image.fromarray(overlay(g, ms[mod], SHOW, 0.5)).resize((tw, th), Image.LANCZOS)
    logo = Image.new("RGB", (tw, th), PAGE); lg = _logo(int(tw * 0.85)); logo.paste(lg, ((tw - lg.size[0]) // 2, (th - lg.size[1]) // 2), lg)
    ab = Image.new("RGB", (tw, th), PAGE); dd = ImageDraw.Draw(ab)
    for n, (lab, colr) in enumerate([("A", OURS), ("B", SUBTLE)]):
        x = tw // 2 - 115 + n * 130; dd.rounded_rectangle((x, 45, x + 100, 125), 16, fill=colr if n == 0 else GREY_FILL)
        dd.text((x + 50, 85), lab, font=font(46, 650), fill=(255, 255, 255) if n == 0 else INK, anchor="mm")
    curve = Image.new("RGB", (tw, th), PAGE); dc = ImageDraw.Draw(curve)
    pts = [(20 + i * (tw - 40) / 9, 30 + (th - 60) * (1 - np.exp(-i / 3.0))) for i in range(10)]
    dc.line(pts, fill=GREEN, width=6, joint="curve"); dc.line((20, th - 25, tw - 20, th - 25), fill=LINE, width=2); dc.line((20, 20, 20, th - 25), fill=LINE, width=2)
    nodes = [("Microscope images", img), ("A model draws the masks", msk), ("Grounded ranks them", logo),
             ("A person answers the few it is unsure of", ab), ("Fixed masks train a better model", curve)]
    cx, cy, rx, ry = W / 2, 560, 660, 320
    arx, ary, gap = 450, 215, 20  # the arrows run on a smaller ellipse inside the pictures, clear of the labels
    ang = [-90 + 72 * i for i in range(5)]
    pos = [(cx + rx * np.cos(np.radians(a)), cy + ry * np.sin(np.radians(a))) for a in ang]
    v = Video("5a_loop", 9.0, still=8.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        for i in range(5):  # arrows: arc from node i to node i+1, drawn in turn
            a0, a1 = ang[i] + gap, ang[i] + 72 - gap; p_ = seg(t, 0.6 + 1.1 * i, 1.3 + 1.1 * i)
            if p_ <= 0: continue
            aa = np.radians(np.linspace(a0, a0 + (a1 - a0) * p_, 40)); xy = list(zip(cx + arx * np.cos(aa), cy + ary * np.sin(aa)))
            d.line(xy, fill=OURS if i == 4 else (150, 150, 150), width=5, joint="curve")
            if p_ >= 1:
                (x1, y1), (x0, y0) = xy[-1], xy[-4]; u = np.array([x1 - x0, y1 - y0]); u /= np.linalg.norm(u) + 1e-9; nrm = np.array([-u[1], u[0]])
                tip = np.array([x1, y1]); d.polygon([tuple(tip + 10 * u), tuple(tip - 16 * u + 11 * nrm), tuple(tip - 16 * u - 11 * nrm)], fill=OURS if i == 4 else (150, 150, 150))
        for i, ((lab, pic), (x, y)) in enumerate(zip(nodes, pos)):
            a = seg(t, 0.1 + 1.1 * i, 0.7 + 1.1 * i)
            if a <= 0: continue
            pw, ph = pic.size
            if pic.mode == "RGBA":
                _paste_alpha(c, pic, (x - pw / 2, y - ph / 2 - 20), a)
            else:
                card(c, pic, (x - pw / 2, y - ph / 2 - 20 + 12 * (1 - a)), alpha=a, radius=12)
            lns = wrap(lab, font(28, 500), 330, d)
            for n, ln in enumerate(lns):  # the top label goes above its picture, clear of the arrows
                yy = y - th / 2 - 40 - 34 * (len(lns) - n) if i == 0 else y + th / 2 + n * 34
                text(d, (x, yy), ln, 28, 500, INK, "ma", alpha=a)
        if t > 6.2:  # a dot goes once round the loop
            q = np.radians(-90 + 360 * ease_out((t - 6.2) / 2.6)); x, y = cx + arx * np.cos(q), cy + ary * np.sin(q)
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=OURS)
        v.put(c)
    v.close()


INSTALL = 'uvx --from "https://github.com/will700/mic-hackathon/archive/refs/heads/submission.zip#subdirectory=shared/app" grounded demo'


def app_shot():
    """A real screenshot of the tool, as `grounded demo` opens it (headless Chrome, 3840x2160). Cached."""
    path = f"{OUT}/app_demo_shot.png"
    if os.path.exists(path): return Image.open(path).convert("RGB")
    import time, urllib.request
    srv = subprocess.Popen(["uv", "run", f"{REPO}/shared/app/run.py", "demo", "--port", "8765"], env={**os.environ, "BROWSER": "true"},
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try: urllib.request.urlopen("http://127.0.0.1:8765/sample/", timeout=1); break
            except Exception: time.sleep(0.5)
        subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1920,1080", "--force-device-scale-factor=2",
                        "--virtual-time-budget=6000", f"--screenshot={path}", "http://127.0.0.1:8765/sample/"], check=True, capture_output=True)
    finally:
        srv.terminate(); srv.wait()
    return Image.open(path).convert("RGB")


@clip
def c_5b_install():
    """Yoel's "Any lab can run it": the one install command typed in a terminal, the tool's reply, and the tool opening (a real screenshot of
    `grounded demo`, 24 sample images). 6 s. The command is the one in the submission README."""
    from PIL import ImageFont
    mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 28)
    shot = app_shot(); sw, sh = 1500, int(1500 * shot.size[1] / shot.size[0]); shot = shot.resize((sw, sh), Image.LANCZOS)
    tx, ty, tw_, th_ = 160, 200, 1600, 520
    full = "$ " + INSTALL; cut = full.index("#"); lines_ = [full[:cut], full[cut:]]  # wrap at the "#", not inside a word
    reply = ["The inbox is open at http://127.0.0.1:8765/sample/", "Keep this window open. Press Ctrl-C to stop."]
    v = Video("5b_install", 6.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        term = Image.new("RGB", (tw_, th_), (11, 11, 12)); dt_ = ImageDraw.Draw(term)
        for n, col in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]): dt_.ellipse((24 + n * 30, 22, 42 + n * 30, 40), fill=col)
        typed = int(len(full) * seg(t, 0.3, 2.4)); left = typed
        for n, ln in enumerate(lines_):
            s_ = ln[:max(0, left)]; left -= len(ln)
            dt_.text((40, 80 + n * 44), s_, font=mono, fill=(235, 235, 235))
        if typed < len(full) and int(t * 2) % 2 == 0:
            pass
        r = seg(t, 2.7, 2.9)
        if r > 0:
            for n, ln in enumerate(reply): dt_.text((40, 80 + (len(lines_) + 1 + n) * 44), ln, font=mono, fill=mix((11, 11, 12), (160, 220, 160) if n == 0 else (170, 170, 170), r))
        card(c, term, (tx, ty), radius=16)
        o = seg(t, 3.1, 4.0)
        if o > 0:
            sc = 0.8 + 0.2 * ease_out((t - 3.1) / 0.9); w2, h2 = int(sw * sc), int(sh * sc)
            card(c, shot, ((W - w2) // 2, H - h2 - 60 + int(80 * (1 - o))), (w2, h2), alpha=o, radius=14)
        v.put(c)
    v.close()


# ---------------------------------------------------------------- the data (for the data description)
DATA = [("Lamella", "FIB-SEM, 2D", [("Images", "169"), ("Masks each", "4"), ("With the answer", "all 169"),
                                      ("Size", "1536 × 1024 px, 8 or 16 bit"), ("Classes", "platinum, lamella, crack, vacuum")]),
        ("Brain tissue, vesicles", "cryo-ET, 3D", [("Volumes", "47 tomograms"), ("Masks each", "8"), ("With the answer", "5"),
                                                   ("Size", "512 × 512, 25 to 135 slices"), ("Voxel", "1.58 nm")]),
        ("Placenta", "X-ray micro-CT, 3D", [("Volumes", "20"), ("Masks each", "10"), ("With the answer", "2"),
                                            ("Size", "512 × 512 × 512"), ("Voxel", "0.81 µm")])]


@clip
def c_data_cards():
    """The three datasets of challenge 1.8 with their facts (docs/notes/2026-12-15-challenge-1.8-brief-and-data.md, vesicle-first-numbers, placenta-first-look):
    a picture with its label, then what we were given. Lamella: dev image img_0146 with its corrected mask."""
    g, ms, pr = lamella("img_0146")
    lam = Image.fromarray(overlay(g, ms[pr], SHOW, 0.42)); box = (540, 360)
    films = [None, movie("beauty_vesicles_page", box), movie("beauty_placenta_page", box)]  # the volumes in 3D, turning slowly
    v = Video("data_cards", 10.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        for n, ((name, kind, rows), film) in enumerate(zip(DATA, films)):
            x0 = 70 + n * 610; a = seg(t, 0.2 + 0.6 * n, 0.9 + 0.6 * n)
            if a <= 0: continue
            im = lam if film is None else film[min(v.k, len(film) - 1)]
            w_, h_ = fit(im.size, (540, 360))
            card(c, im, (x0 + (540 - w_) // 2, 180 + (360 - h_) // 2 + int(20 * (1 - a))), (w_, h_), alpha=a)
            text(d, (x0, 578), name, 34, 600, INK, alpha=a); text(d, (x0, 624), kind, 26, 400, SUBTLE, alpha=a)
            for k, (key, val) in enumerate(rows[:3]):
                b = seg(t, 2.2 + 0.25 * k + 0.4 * n, 2.8 + 0.25 * k + 0.4 * n)
                y = 690 + k * 62
                d.line((x0, y - 12, x0 + 540, y - 12), fill=mix(PAGE, LINE, b), width=2)
                text(d, (x0, y + 4), key, 24, 400, SUBTLE, alpha=b)
                text(d, (x0 + 540, y + 4), val, 24, 600 if k < 3 else 500, OURS if k == 2 else INK, "ra", alpha=b)
        v.put(c)
    v.close()


@clip
def c_data_candidates():
    """What we are given for one case of each dataset: every candidate mask, side by side (lamella img_0146: 4; vesicles CryoET020: 8, one slice;
    placenta WL011: 10, the middle slice). They look nearly the same: the job is to put them in order without the answer."""
    import glob
    g, ms, pr = lamella("img_0146")
    lam = [Image.fromarray(overlay(g, ms[k], SHOW, 0.45)) for k in "ABCD"]
    ves, pla = cand3d("CryoET020"), cand3d("WL011")  # 3D, the same camera for every mask of a volume
    rows = [("Lamella", "4 masks", lam, 4), ("Vesicles", "8 masks", ves, 8), ("Placenta", "10 masks", pla, 10)]
    v = Video("data_candidates", 9.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        for r, (name, sub, ims, n) in enumerate(rows):
            y0 = 70 + r * 330; a = seg(t, 0.2 + 1.2 * r, 0.8 + 1.2 * r)
            text(d, (70, y0 + 90), name, 34, 600, INK, alpha=a); text(d, (70, y0 + 136), sub, 24, 400, SUBTLE, alpha=a)
            size = min(250, (1920 - 420 - 70 - (n - 1) * 12) // n)
            for k, im in enumerate(ims):
                b = seg(t, 0.4 + 1.2 * r + 0.08 * k, 0.9 + 1.2 * r + 0.08 * k)
                if b <= 0: continue
                w_, h_ = fit(im.size, (size, 250))
                card(c, im, (420 + k * (size + 12), y0 + (250 - h_) // 2 + int(14 * (1 - b))), (w_, h_), alpha=b, radius=8)
        v.put(c)
    v.close()


# ---------------------------------------------------------------- the architecture (methods)
def arrow(d, a, b, colr=(150, 150, 150), w=4, p=1.0, head=14):
    """A straight arrow from a to b, drawn up to the share p."""
    a, b = np.array(a, float), np.array(b, float); e = a + (b - a) * p
    if p <= 0: return
    d.line([tuple(a), tuple(e)], fill=colr, width=w)
    if p >= 1:
        u = (b - a) / (np.linalg.norm(b - a) + 1e-9); n_ = np.array([-u[1], u[0]])
        d.polygon([tuple(b), tuple(b - head * 1.4 * u + head * .8 * n_), tuple(b - head * 1.4 * u - head * .8 * n_)], fill=colr)


def tag(d, x, y, s, colr, a):
    f = font(20, 500); w = d.textlength(s, font=f) + 24
    d.rounded_rectangle((x, y, x + w, y + 32), 16, fill=mix(PAGE, mix(PAGE, colr, .12), a), outline=mix(PAGE, colr, a), width=2)
    d.text((x + 12, y + 16), s, font=f, fill=mix(PAGE, colr, a), anchor="lm"); return w + 8


@clip
def c_2a_architecture():
    """The architecture for the video: few words, the voice says the rest."""
    architecture("2a_architecture", words=False)


@clip
def c_fig_architecture():
    """The same with every explanation, as a figure for the write-up (its last frame, fig_architecture.png)."""
    architecture("fig_architecture", words=True)


def architecture(name, words):
    """How Grounded judges, from judge v7 (shared/app/mask_inbox/judge/v7/): a folder of masks, copies judged once, three questions (with the
    objects each is used for), then the ranking, the error map and the verdict at one of three levels of care, a person on the unsure places, and
    the corrected masks back to the lab. The last frame is the figure for the write-up."""
    g, ms, pr = lamella("img_0146"); models = [k for k in "ABCD" if k != pr]
    tw, th = 220, 147
    thumbs = [Image.fromarray(g).resize((tw, th), Image.LANCZOS)] + [Image.fromarray(overlay(g, ms[k], SHOW, 0.45)).resize((tw, th), Image.LANCZOS) for k in models]
    OBJ = {"Lamella": OURS, "Vesicles": ONE, "Placenta": (140, 90, 40), "Any object": SUBTLE}
    Q = [("Does it fit the image?", "Learns what each material looks like where all the masks agree, then scores each mask where they differ", ["Lamella", "Placenta"]),
         ("Is it physically possible?", "A lamella is one slab: a mask that breaks it into pieces goes behind", ["Lamella"]),
         ("Do the other masks back it up?", "Overlap with a vote of the other masks. No mask votes for itself", ["Lamella", "Vesicles", "Placenta", "Any object"])]
    OUTS = [("Ranking", "every mask, best first"), ("Error map", "where each mask is probably wrong"), ("Verdict", "for each image, at one of three levels of care")]
    ch, gap_ = (190, 22) if words else (140, 40)  # card height; the lean cards are shorter, with more room between
    if not words:
        OUTS = [("Ranking", "every mask, best first"), ("Error map", "likely mistakes"), ("Verdict", "")]
    v = Video(name, 14.0, still=13.5)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        # 1. the folder
        a = seg(t, 0.2, 0.9)
        text(d, (190, 250), "Your folder", 34, 600, INK, "ma", alpha=a)
        if words: text(d, (190, 296), "an image or a volume,", 22, 400, SUBTLE, "ma", alpha=a); text(d, (190, 324), "and the masks of your models", 22, 400, SUBTLE, "ma", alpha=a)
        for n, im in enumerate(thumbs):
            b = seg(t, 0.3 + 0.15 * n, 0.8 + 0.15 * n)
            if b > 0: card(c, im, (80 + 14 * n, 380 + 52 * n), alpha=b, radius=10)
        if words:
            text(d, (190, 712), "Copies are judged once", 22, 400, SUBTLE, "ma", alpha=seg(t, 1.2, 1.8))
            text(d, (820, 928), "One or two masks: each is checked alone, and a person decides", 20, 400, SUBTLE, "ma", alpha=seg(t, 6.0, 6.6))
        arrow(d, (345, 540), (420, 540), p=seg(t, 1.4, 1.9))
        # 2. the judge: three questions
        jb = seg(t, 1.8, 2.4)
        if jb > 0:
            d.rounded_rectangle((430, 170, 1210, 910 if words else 815), 22, fill=mix(PAGE, (251, 250, 246), jb), outline=mix(PAGE, LINE, jb), width=2)
            text(d, (460, 196), "Judge v7", 30, 650, INK, alpha=jb)
            text(d, (1180, 202), "no neural network · nothing to download", 22, 400, SUBTLE, "ra", alpha=jb)
        for n, (q, how, objs) in enumerate(Q):
            b = seg(t, 2.4 + 1.3 * n, 3.1 + 1.3 * n)
            if b <= 0: continue
            y = 260 + n * (ch + gap_) + (0 if words else 25)
            d.rounded_rectangle((460, y, 1180, y + ch), 16, fill=mix(PAGE, (255, 255, 255), b), outline=mix(PAGE, OURS, b), width=2)
            d.ellipse((482, y + 24, 526, y + 68), fill=mix(PAGE, OURS, b)); text(d, (504, y + 46), str(n + 1), 26, 650, (255, 255, 255), "mm")
            text(d, (546, y + 28), q, 32, 600, OURS, alpha=b)
            for k, ln in enumerate(wrap(how, font(22, 400), 600, d)[:2] if words else []):
                text(d, (546, y + 80 + k * 30), ln, 22, 400, TEXT, alpha=b)
            x = 546
            for o in objs: x += tag(d, x, y + ch - 46, o, OBJ[o], b)
        # 3. what comes out
        arrow(d, (1215, 540), (1290, 540), p=seg(t, 6.4, 6.9))
        for n, (h, sub) in enumerate(OUTS):
            b = seg(t, 6.8 + 0.5 * n, 7.4 + 0.5 * n)
            if b <= 0: continue
            y = 260 + n * (ch + gap_) + (0 if words else 25)
            d.rounded_rectangle((1300, y, 1600, y + ch), 16, fill=mix(PAGE, (255, 255, 255), b), outline=mix(PAGE, LINE, b), width=2)
            text(d, (1324, y + 28), h, 32, 600, INK, alpha=b)
            for k, ln in enumerate(wrap(sub, font(22, 400), 250, d)[:2]):
                text(d, (1324, y + 80 + k * 30), ln, 22, 400, SUBTLE, alpha=b)
            if n == 2:
                x = 1324
                for lab, colr in (("Accept", GREEN), ("Ask you", AMBER_TEXT), ("Send back", RED)):
                    text(d, (x, y + ch - 44), lab, 20, 600, colr, alpha=b); x += d.textlength(lab, font=font(20, 600)) + 10
        cm = seg(t, 8.4, 9.0)
        text(d, (1450, 880 if words else 800), "cautious · balanced · lenient", 22, 500, SUBTLE, "ma", alpha=cm)
        # 4. a person, and back to the lab
        arrow(d, (1605, 540), (1660, 540), p=seg(t, 9.2, 9.6))
        b = seg(t, 9.5, 10.1)
        if b > 0:
            d.rounded_rectangle((1670, 400, 1880, 680), 16, fill=mix(PAGE, (255, 255, 255), b), outline=mix(PAGE, LINE, b), width=2)
            text(d, (1775, 424), "You", 32, 600, INK, "ma", alpha=b)
            for k, ln in enumerate(["answer A or B", "where it is", "unsure"] if words else ["A or B?"]):
                text(d, (1775, 476 + k * 30), ln, 22, 400, SUBTLE, "ma", alpha=b)
            for k, (lab, colr) in enumerate((("A", OURS), ("B", GREY_FILL))):
                x = 1712 + k * 70; d.rounded_rectangle((x, 606, x + 56, 656), 10, fill=mix(PAGE, colr, b))
                text(d, (x + 28, 631), lab, 28, 650, (255, 255, 255) if k == 0 else INK, "mm", alpha=b)
        lp = seg(t, 10.4, 11.8)  # the loop back: corrected masks go to the lab, the model is retrained
        if lp > 0:
            pts = [(1775, 690), (1775, 990), (190, 990), (190, 752)]
            seglen = [abs(pts[i + 1][0] - pts[i][0]) + abs(pts[i + 1][1] - pts[i][1]) for i in range(3)]; todo = lp * sum(seglen)
            for i in range(3):
                q = min(1.0, todo / seglen[i]) if todo > 0 else 0
                if q > 0: arrow(d, pts[i], pts[i + 1], colr=OURS, w=4, p=q, head=14 if i == 2 else 0)
                todo -= seglen[i]
            text(d, (980, 1000), "Export: the right masks go back to the lab, to train a better model" if words else "Back to the lab", 24, 500, OURS, "ma", alpha=seg(t, 11.4, 12.0))
        v.put(c)
    v.close()


# ---------------------------------------------------------------- judge v7 as it really is: one rule per object
MA = f"{REPO}/data/_work/video/manim_assets"; C3 = f"{REPO}/data/_work/video/cand3d"


def _pic(path, box):
    im = Image.open(path).convert("RGB"); return im.resize(fit(im.size, box), Image.LANCZOS)


def _stack(paths, box):
    """Three candidate pictures fanned on top of each other: 'a vote of the others'."""
    w, h = box; c = Image.new("RGB", box, PAGE)
    for k, pth in enumerate(paths[:3]):
        im = _pic(pth, (int(w * .72), int(h * .72))); x, y = int(k * w * .13), int(k * h * .13)
        ImageDraw.Draw(c).rectangle((x - 2, y - 2, x + im.size[0] + 1, y + im.size[1] + 1), fill=LINE); c.paste(im, (x, y))
    return c


def _venn(box):
    """Three overlapping outlines: masks of an unknown object, compared with each other."""
    w, h = box; c = Image.new("RGBA", box, PAGE + (255,)); r = h * .3
    for k, (dx, dy) in enumerate(((-.16, .1), (.16, .1), (0, -.14))):
        o = Image.new("RGBA", box, (0, 0, 0, 0)); ImageDraw.Draw(o).ellipse((w / 2 + dx * w - r, h / 2 + dy * h - r, w / 2 + dx * w + r, h / 2 + dy * h + r),
                                                                          fill=ONE + (70,), outline=ONE + (255,), width=3)
        c = Image.alpha_composite(c, o)
    return c.convert("RGB")


def _rank_icon(box):
    w, h = box; c = Image.new("RGB", box, PAGE); d = ImageDraw.Draw(c)
    for k, f in enumerate((1.0, .7, .45)):
        y = 14 + k * (h - 28) / 3; d.rounded_rectangle((44, y, 44 + (w - 60) * f, y + (h - 28) / 3 - 10), 8, fill=OURS if k == 0 else GREY)
        d.text((14, y + (h - 28) / 6 - 5), str(k + 1), font=font(26, 650), fill=OURS if k == 0 else SUBTLE, anchor="lm")
    return c


def judge_tree(name, words):
    """Judge v7 (shared/app/mask_inbox/judge/v7/) as it is: copies counted once, then one rule per object, each giving an order, an error map and
    a verdict. Lamella (lamella.py): the mask that fits the image best where the masks differ comes first, masks in pieces go behind, the rest by
    agreement; Accept, ask or send back at three levels of care. Vesicles (volumes.py): overlap with a vote of the others (STAPLE from 6 masks, the
    middle overlap for 3 to 5). Placenta: a vote in which masks that fit the image count for more. Any other object (general.py): agreement, and a
    person always decides. One or two masks: no order for volumes; a person decides."""
    S = (170, 120)
    gv = sorted(f for f in os.listdir(C3) if f.startswith("CryoET020_") and "label" not in f)
    gp = sorted(f for f in os.listdir(C3) if f.startswith("WL011_") and "label" not in f)
    objs = [_pic(f"{MA}/mask0.png", S), _pic(f"{C3}/CryoET020_label.png", S), _pic(f"{C3}/WL011_label.png", S), None]
    lanes = [("Lamella", [(_pic(f"{MA}/differ.png", S), "Best image fit", "fits the image best where the masks differ"),
                          (_pic(f"{MA}/pieces.png", S), "In pieces: behind", "a lamella in pieces goes behind"),
                          (_pic(f"{MA}/vote.png", S), "Rest: agreement", "the others by agreement")], [("Accept", GREEN), ("Ask", AMBER_TEXT), ("Back", RED)]),
             ("Vesicles", [(_stack([f"{C3}/{f}" for f in gv], S), "Vote of the others", "vote of the others, each left out of its own (6+ masks)")], [("Accept", GREEN), ("Ask", AMBER_TEXT)]),
             ("Placenta", [(_pic(f"{REPO}/data/_work/video/beauty_placenta_page.png", S), "Image fit", "how well each fits the image"),
                           (_stack([f"{C3}/{f}" for f in gp], S), "Weighted vote", "a vote where good fits count more")], [("Accept", GREEN), ("Ask", AMBER_TEXT)]),
             ("Any object", [(_venn(S), "Agreement", "agreement with the others (a vote from 5 masks)")], [("Ask", AMBER_TEXT)])]
    em = _pic(f"{MA}/errormap.png", (200, 133)); rk = _rank_icon((200, 133))
    Y = [150, 370, 590, 810]; X0 = 300
    v = Video(name, 13.0, still=12.5)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        a = seg(t, .1, .7)  # the masks come in, copies count once
        for k in range(3):
            if a > 0: card(c, _pic(f"{MA}/mask{k}.png", (120, 80)), (30 + 10 * k, 470 + 26 * k), alpha=a, radius=6)
        text(d, (95, 430), "Masks", 26, 600, INK, "ma", alpha=a)
        if words: text(d, (95, 600), "copies count once", 20, 400, SUBTLE, "ma", alpha=a)
        for n, (obj, steps, verdicts) in enumerate(lanes):
            b = seg(t, .8 + 1.9 * n, 1.4 + 1.9 * n); y = Y[n]
            if b <= 0: continue
            arrow(d, (180, 540), (X0 - 14, y + 60), colr=mix(PAGE, (170, 170, 170), b), w=3, head=10)
            if objs[n] is not None: card(c, objs[n], (X0, y), alpha=b, radius=10)
            else:
                d.rounded_rectangle((X0, y, X0 + S[0], y + S[1]), 10, fill=mix(PAGE, GREY_FILL, b)); text(d, (X0 + S[0] / 2, y + S[1] / 2), "?", 64, 650, SUBTLE, "mm", alpha=b)
            text(d, (X0 + S[0] / 2, y + S[1] + 12), obj, 24, 600, INK, "ma", alpha=b)
            x = X0 + S[0] + 60
            for k, (im, short, long_) in enumerate(steps):
                s_ = seg(t, 1.1 + 1.9 * n + .35 * k, 1.6 + 1.9 * n + .35 * k)
                if s_ <= 0: continue
                arrow(d, (x - 50, y + S[1] / 2), (x - 8, y + S[1] / 2), colr=mix(PAGE, (170, 170, 170), s_), w=3, head=9)
                card(c, im, (x, y), alpha=s_, radius=10)
                for j, ln in enumerate(wrap(long_ if words else short, font(20, 500), S[0] + 30, d)[:3]):
                    text(d, (x + S[0] / 2, y + S[1] + 10 + j * 24), ln, 20, 500, TEXT if words else SUBTLE, "ma", alpha=s_)
                x += S[0] + 70
            g = seg(t, 1.9 + 1.9 * n, 2.4 + 1.9 * n); xv = 1330
            if g > 0:
                arrow(d, (max(x - 50, xv - 110), y + S[1] / 2), (xv - 12, y + S[1] / 2), colr=mix(PAGE, (170, 170, 170), g), w=3, head=9)
                for j, (lab, col) in enumerate(verdicts):
                    chip(d, (xv, y + 4 + j * 40), lab, 22, fg=mix(PAGE, col, g), border=mix(PAGE, col, g))
        o = seg(t, 9.0, 9.8)  # what every lane gives
        if o > 0:
            d.line((1500, 140, 1500, 960), fill=mix(PAGE, LINE, o), width=2)
            text(d, (1700, 150), "Each gives", 26, 600, INK, "ma", alpha=o)
            card(c, rk, (1600, 210), alpha=o, radius=10, shadow=False); text(d, (1700, 352), "an order", 22, 500, SUBTLE, "ma", alpha=o)
            card(c, em, (1600, 420), alpha=o, radius=10); text(d, (1700, 562), "an error map", 22, 500, SUBTLE, "ma", alpha=o)
            for j, (lab, col) in enumerate((("Accept", GREEN), ("Ask", AMBER_TEXT), ("Back", RED))):
                chip(d, (1700, 630 + j * 42), lab, 22, fg=mix(PAGE, col, o), border=mix(PAGE, col, o), anchor="ma")
            text(d, (1700, 770), "a verdict", 22, 500, SUBTLE, "ma", alpha=o)
            if words: text(d, (1700, 800), "lamella: at 3 levels of care", 20, 400, SUBTLE, "ma", alpha=o)
        f = seg(t, 10.4, 11.0)
        text(d, (900, 1020), "1 or 2 masks: a person decides" if not words else "1 or 2 masks: lamella by 5 shape and edge checks, volumes unordered; a person decides",
             22, 500, SUBTLE, "ma", alpha=f)
        if words: text(d, (W / 2, 60), "Judge v7: one rule per object · no neural network · nothing to download", 26, 600, INK, "ma", alpha=seg(t, .1, .7))
        v.put(c)
    v.close()


@clip
def c_2a_judge_v7():
    """Judge v7 as it really is, few words, for the video."""
    judge_tree("2a_judge_v7", False)


@clip
def c_fig_judge_v7():
    """The same with the explanations, a figure for the methods section."""
    judge_tree("fig_judge_v7", True)


# ---------------------------------------------------------------- part 4: what our numbers mean, and how they grew
def _lam_thumb(g, m, box):
    im = Image.fromarray(overlay(g, m, SHOW, 0.42)); return im.resize(fit(im.size, box), Image.LANCZOS)


@clip
def c_4_scores_explained():
    """What our two kinds of number mean, on real data. Lamella: the 4 masks of dev image img_0146 (D is the corrected one); judge v7 orders them
    D, A, C, B, so the corrected mask is put first: one hit. The score is the share of images with a hit; guessing gets 1 in 4.
    3D: the 8 masks of vesicle volume CryoET020 in our order (submission CSV) and in the true order (Dice with the label), joined by lines;
    the order score (Spearman) is 1 when the two orders are the same and 0 when ours is no better than luck. Here 0.95: two neighbours swapped."""
    g, ms, pr = lamella("img_0146"); judged = ["D", "A", "C", "B"]; assert pr == "D"
    S = (170, 113); th = {k: _lam_thumb(g, ms[k], S) for k in "ABCD"}
    ours = ["329", "091", "225", "124", "195", "121", "286", "090"]
    dice = {"329": .876, "091": .8831, "225": .8688, "124": .8676, "195": .8215, "121": .8188, "286": .802, "090": .8029}
    true = sorted(ours, key=lambda k: -dice[k])
    V = {k: _pic(f"{C3}/CryoET020_{k}.png", (96, 66)) for k in ours}
    v = Video("4_scores_explained", 14.0, still=13.5)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        # left: lamella, corrected first?
        a = seg(t, .2, .8); X = 90
        text(d, (X + 390, 90), "Lamella", 34, 600, INK, "ma", alpha=a)
        m = ease_out(seg(t, 2.0, 3.4))
        for k in "ABCD":
            x0 = X + "ABCD".index(k) * 200; x1 = X + judged.index(k) * 200; x = x0 + (x1 - x0) * m
            y = 200 + 40 * np.sin(np.pi * m) * (1 if k == "D" else -1) * (judged.index(k) != "ABCD".index(k))
            card(c, th[k], (int(x), int(y)), alpha=a, radius=8)
            if k == pr: chip(d, (int(x) + S[0] // 2, int(y) + S[1] + 14), "corrected", 20, fg=mix(PAGE, GREEN, a), border=mix(PAGE, GREEN, a), anchor="ma")
        b = seg(t, 3.4, 4.0)
        for n in range(4): text(d, (X + n * 200 + S[0] // 2, 165), str(n + 1), 28, 650, OURS if n == 0 else SUBTLE, "ma", alpha=b)
        text(d, (X + 390, 400), "Judge's order", 24, 500, SUBTLE, "ma", alpha=b)
        h = seg(t, 4.2, 4.8)
        if h > 0:
            cx, cy = X + 85, 520; d.line((cx - 34, cy, cx - 8, cy + 26, cx + 40, cy - 30), fill=mix(PAGE, GREEN, h), width=12, joint="curve")
            text(d, (cx + 80, cy - 4), "Corrected mask put first", 32, 600, INK, "lm", alpha=h)
        q = seg(t, 5.2, 5.8)
        if q > 0:  # 1 image -> the share of images
            for n in range(20):
                hit = n % 3 != 2; xx = X + 40 + n * 36
                d.rounded_rectangle((xx, 640, xx + 26, 666), 5, fill=mix(PAGE, OURS if hit else (222, 222, 222), seg(t, 5.2 + n * .04, 5.6 + n * .04)))
            text(d, (X + 390, 700), "Score: share of images where it is first", 26, 500, SUBTLE, "ma", alpha=q)
            text(d, (X + 390, 790), "Guessing: 1 in 4 (25%)", 30, 600, (150, 150, 150), "ma", alpha=seg(t, 6.0, 6.6))
        # right: 3D, our order against the true order
        r = seg(t, 7.0, 7.6); RX = 1060
        d.line((1000, 120, 1000, 960), fill=mix(PAGE, LINE, r), width=2)
        text(d, (RX + 380, 90), "Vesicles, placenta", 34, 600, INK, "ma", alpha=r)
        text(d, (RX + 60, 150), "Our order", 24, 500, SUBTLE, "ma", alpha=r); text(d, (RX + 700, 150), "True order", 24, 500, SUBTLE, "ma", alpha=r)
        for n, k in enumerate(ours):
            y = 190 + n * 80; s_ = seg(t, 7.2 + n * .08, 7.6 + n * .08)
            if s_ > 0: card(c, V[k], (RX + 12, y), alpha=s_, radius=6, shadow=False)
        ln = seg(t, 8.4, 9.6)
        for n, k in enumerate(true):
            y = 190 + n * 80; s_ = seg(t, 8.0 + n * .08, 8.4 + n * .08)
            if s_ > 0: card(c, V[k], (RX + 652, y), alpha=s_, radius=6, shadow=False)
            j = ours.index(k)
            if ln > 0:
                y0 = 190 + j * 80 + 33; y1 = y + 33; col = OURS if j == n else (240, 120, 110)
                xa, xb = RX + 120, RX + 640; xe = xa + (xb - xa) * ln
                d.line((xa, y0, xe, y0 + (y1 - y0) * ln), fill=mix(PAGE, col, .9), width=4)
        sc = seg(t, 10.2, 10.8)
        if sc > 0:  # the 0..1 scale with this volume on it
            x0, x1, y = RX + 60, RX + 700, 880
            d.rounded_rectangle((x0, y, x1, y + 14), 7, fill=mix(PAGE, GREY_FILL, sc))
            text(d, (x0, y + 30), "0  luck", 22, 500, SUBTLE, "la", alpha=sc); text(d, (x1, y + 30), "same order  1", 22, 500, SUBTLE, "ra", alpha=sc)
            p = seg(t, 10.8, 11.8); xm = x0 + (x1 - x0) * .95 * p
            if p > 0:
                d.ellipse((xm - 14, y - 7, xm + 14, y + 21), fill=OURS)
                text(d, (xm, y - 58), f"{.95 * p:.2f}", 36, 650, OURS, "ma", alpha=p)
        v.put(c)
    v.close()


JUDGE_STEPS = ["Night 1", "v5", "v6", "v7"]
PROGRESS = [  # (object, what, numbers per step, luck, axis top, format, held-back point)
    ("Lamella", "corrected mask first, 132 images", [32, 59, 72, 72], 25, 100, "{:.0f}%", 67.6),
    ("Vesicles", "order, 5 labelled volumes", [.72, .89, .98, .98], 0, 1, "{:.2f}", None),
    ("Placenta", "order, 2 labelled volumes", [.93, .93, .94, .96], 0, 1, "{:.2f}", None)]


@clip
def c_4_judge_progress():
    """How the judge grew, from the experiment log (shared/explorer/web/results/experiments.json) and judge/v7/card.json, all with every given mask:
    lamella corrected mask first on the 132 dev images 32% (overnight judge, 16 Dec 08:18) -> 59% (v5, 09:12) -> 72% (v6, 16 Dec evening, with
    Fred's one-piece rule and the 16-bit fixes) -> 72% (v7, 95 of 132; same maths, no neural network); then 68% on the 37 held-back images it never
    saw (the honest number: part of the lamella rule was chosen on the 132). Vesicles order 0.72 -> 0.89 -> 0.98 -> 0.98, placenta 0.93 -> 0.93 ->
    0.94 -> 0.96 (labelled volumes, real labels)."""
    v = Video("4_judge_progress", 12.0, still=11.5)
    PW, PH, Y0 = 500, 520, 230
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        for n, (obj, what, vals, luck, top, fmt, held) in enumerate(PROGRESS):
            X = 120 + n * 600; a = seg(t, .2 + .3 * n, .8 + .3 * n)
            text(d, (X + PW / 2, 90), obj, 36, 600, INK, "ma", alpha=a)
            text(d, (X + PW / 2, 140), what, 22, 400, SUBTLE, "ma", alpha=a)
            yv = lambda z: Y0 + PH - PH * z / top
            d.line((X, Y0 + PH, X + PW, Y0 + PH), fill=mix(PAGE, LINE, a), width=2)
            for x_ in range(X, X + PW, 22): d.line((x_, yv(luck), x_ + 10, yv(luck)), fill=mix(PAGE, (190, 190, 190), a), width=2)
            text(d, (X + PW, yv(luck) - 10), "luck", 20, 500, (160, 160, 160), "rd", alpha=a)
            xs = [X + 40 + k * (PW - 80) / 3 for k in range(4)]
            for k, s_ in enumerate(JUDGE_STEPS): text(d, (xs[k], Y0 + PH + 18), s_, 22, 600 if k == 3 else 500, INK if k == 3 else SUBTLE, "ma", alpha=a)
            for k in range(4):
                p = seg(t, 1.5 + 1.2 * k, 2.3 + 1.2 * k)
                if p <= 0: continue
                if k: d.line((xs[k - 1], yv(vals[k - 1]), xs[k - 1] + (xs[k] - xs[k - 1]) * p, yv(vals[k - 1] + (vals[k] - vals[k - 1]) * p)), fill=OURS, width=6)
                if p >= 1:
                    d.ellipse((xs[k] - 11, yv(vals[k]) - 11, xs[k] + 11, yv(vals[k]) + 11), fill=OURS)
                    text(d, (xs[k], yv(vals[k]) - 24), fmt.format(vals[k]), 28 if k == 3 else 22, 650 if k == 3 else 500, OURS if k == 3 else SUBTLE, "md")
            if held is not None:
                h = seg(t, 7.2, 8.0)
                if h > 0:
                    hx = xs[3] + 50; hy = yv(held)
                    d.ellipse((hx - 12, hy - 12, hx + 12, hy + 12), outline=mix(PAGE, INK, h), width=4, fill=PAGE)
                    text(d, (hx + 4, hy + 24), f"{held:.0f}%", 26, 650, INK, "ma", alpha=h)
                    text(d, (hx + 4, hy + 56), "37 new", 20, 500, SUBTLE, "ma", alpha=h)
                    text(d, (hx + 4, hy + 80), "images", 20, 500, SUBTLE, "ma", alpha=h)
        text(d, (W / 2, 950), "15 to 17 December · every mask given by the organisers", 24, 400, SUBTLE, "ma", alpha=seg(t, 8.5, 9.2))
        v.put(c)
    v.close()


if __name__ == "__main__":
    names = sys.argv[1:] or list(CLIPS)
    for n in names: CLIPS[n]()
