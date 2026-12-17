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
import sys, os, csv, json, datetime as dt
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
                d.rounded_rectangle((x - 8, y - 8, x + 428, y + 288), 20, outline=mix(PAGE, BLUE, r), width=6)
            text(d, (x + 210, y + 310), f"Mask {k}", 30, 500, TEXT, "ma", alpha=1 if win else 1 - 0.6 * r)
            if win:
                text(d, (x + 210, y + 356), "corrected by a person", 28, 500, BLUE, "ma", alpha=r)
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
    vs, vg = vesicle_slice(); ps, pg = placenta_slice()
    lam = Image.fromarray(overlay(g, ms[pr], SHOW, 0.42))
    ves = Image.fromarray(overlay(vs, vg.astype(int), {1: ONE}, 0.55)); pla = Image.fromarray(overlay(ps, pg.astype(int), {1: ONE}, 0.28))
    ves_raw, pla_raw = Image.fromarray(vs), Image.fromarray(ps)
    items = [(lam, None, "Lamella", "FIB-SEM, 2D"), (ves, ves_raw, "Brain tissue, vesicles", "cryo-ET, 3D"), (pla, pla_raw, "Placenta", "X-ray, 3D")]
    v = Video("1c_three_datasets", 7.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        for n, (im, raw, name, kind) in enumerate(items):
            box = (560, 560); w_, h_ = fit(im.size, box)
            x = 60 + n * 620 + (560 - w_) // 2; y = 220 + (560 - h_) // 2
            if n == 0:
                big = fit(im.size, (1380, 920)); s = seg(t, 0.3, 1.6)
                ww, hh = int(big[0] + (w_ - big[0]) * s), int(big[1] + (h_ - big[1]) * s)
                xx, yy = int((W - big[0]) / 2 + (x - (W - big[0]) / 2) * s), int((H - big[1]) / 2 + (y - (H - big[1]) / 2) * s)
                card(c, im, (xx, yy), (ww, hh)); a = seg(t, 1.4, 2.0)
            else:
                a = seg(t, 1.2 + 0.5 * n, 2.0 + 0.5 * n)
                lab = seg(t, 3.2 + 0.4 * n, 4.0 + 0.4 * n)
                img = Image.blend(raw.convert("RGB"), im.convert("RGB"), lab)
                card(c, img, (x + int(60 * (1 - a)), y), (w_, h_), alpha=a)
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
            border = mix(PAGE, mix(BLUE, LINE, grey) if i in lit or grey < 1 else LINE, appear)
            fill = mix(PAGE, mix((255, 255, 255), GREY_FILL, grey), appear)
            if id_ == "ours-nn":
                border = mix(PAGE, mix(AMBER, LINE, grey), appear)
            d.rounded_rectangle((x, y + 8 * (1 - appear), x + w_, y + h_ + 8 * (1 - appear)), 12, fill=fill, outline=border, width=3 if (i in lit and move > 0) else 2)
            ink = mix(PAGE, mix(INK, GREY, grey), appear); sub = mix(PAGE, mix(SUBTLE, (205, 205, 205), grey), appear)
            if i in lit and move > 0.5:
                a = seg(move, 0.5, 1)
                text(d, (x + w_ / 2, y + 66), LIT[id_], 34, 600, mix(PAGE, BLUE, a), "ma")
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
    col = {"kept": BLUE, "dropped": AMBER, "other": GREY}; rad = {"kept": 11, "dropped": 11, "other": 6}
    v = Video("2a_experiments_timeline", 9.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c); now = hmin + (hmax - hmin) * seg(t, 0.6, 7.2)
        for day, lab in enumerate(("15 Dec", "16 Dec", "17 Dec")):
            xd = X0 + (24 * day - hmin) / (hmax - hmin) * (X1 - X0)
            if day: d.line((xd, 300, xd, 860), fill=LINE, width=2)
            text(d, (max(xd + 12 * (X1 - X0) / (hmax - hmin), X0 + 140), 890), lab, 28, 500, SUBTLE, "ma")
        x_now = X0 + (now - hmin) / (hmax - hmin) * (X1 - X0)
        d.line((x_now, 300, x_now, 860), fill=mix(PAGE, BLUE, 0.35 * (1 - seg(t, 7.2, 7.8))), width=2)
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
        rb[loose] = rb[loose] * (1 - hi) + np.array(RED) * hi
        rb[ring] = rb[ring] * (1 - hi * (0.4 + 0.6 * pulse)) + np.array(RED) * hi * (0.4 + 0.6 * pulse)
        a0, a1 = seg(t, 0, 0.6), seg(t, 0.3, 0.9)
        card(c, left, (X[0], Y0), box, alpha=a0); card(c, Image.fromarray(rb.astype(np.uint8)), (X[1], Y0), box, alpha=a1)
        text(d, (X[0] + box[0] / 2, Y0 + box[1] + 30), "One piece", 36, 600, mix(PAGE, GREEN, seg(t, 3.2, 3.8)), "ma")
        text(d, (X[0] + box[0] / 2, Y0 + box[1] + 80), "corrected by a person", 28, 400, SUBTLE, "ma", alpha=a0)
        text(d, (X[1] + box[0] / 2, Y0 + box[1] + 30), f"{int(loose.sum()):,} pixels broken off", 36, 600, mix(PAGE, RED, hi), "ma")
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
        f[truth_ring] = f[truth_ring] * (1 - b) + np.array(BLUE) * b
        img = Image.fromarray(f.clip(0, 255).astype(np.uint8))
        z = 1 + 1.4 * seg(t, 2.8, 4.6)  # zoom towards the marked place
        cw_, ch_ = g.shape[1] / z, g.shape[0] / z
        l = np.clip(cx - cw_ / 2, 0, g.shape[1] - cw_); tp = np.clip(cy - ch_ / 2, 0, g.shape[0] - ch_)
        img = img.crop((int(l), int(tp), int(l + cw_), int(tp + ch_)))
        box = (1380, 920); card(c, img, ((W - box[0]) // 2, 60), box)
        if a > 0.5 and b < 0.5:
            chip(d, ((W - box[0]) // 2 + 24, 84), "Probably wrong here", 28, fg=DOUBT[2])
        if b > 0.5:
            chip(d, ((W - box[0]) // 2 + 24, 84), "Really wrong (corrected mask)", 28, fg=BLUE)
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
        f = base.copy(); f[diff] = f[diff] * (1 - red) + np.array(RED) * red
        img = Image.fromarray(f.clip(0, 255).astype(np.uint8)).crop((int(l), int(tp), int(np.ceil(l + cw_)), int(np.ceil(tp + ch_))))
        img = img.resize((1380, 920), Image.LANCZOS)
        card(c, img, ((W - 1380) // 2, 40))
        if t > 0.6:
            text(d, (W / 2, 1000), f"{same * 100:.1f}% of pixels the same", 40, 600, INK, "ma", alpha=seg(t, 0.6, 1.2) * (1 - red))
            text(d, (W / 2, 1000), f"{int(diff.sum()):,} pixels different, of {diff.size:,}", 40, 600, RED, "ma", alpha=red)
        v.put(c)
    v.close()


def tiles(d, x, y, states, size=30, gap=8, per_row=37, a=1.0):
    col = {"pick": BLUE, "miss": (225, 225, 225), "acc": GREEN, "bad": RED, "rev": (225, 225, 225), "rej": (120, 120, 120)}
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
        for row, (lab, val, colr, a) in enumerate((("Grounded", 67.6 * p, BLUE, seg(t, 3.0, 3.4)), ("Guessing", 25.0, (170, 170, 170), q))):
            yy = 520 + row * 170
            text(d, (X, yy - 54), lab, 34, 600, INK, alpha=a)
            d.rounded_rectangle((X, yy, X + bw, yy + 64), 12, fill=mix(PAGE, GREY_FILL, a))
            if val > 0: d.rounded_rectangle((X, yy, X + bw * val / 100, yy + 64), 12, fill=mix(PAGE, colr, a))
            text(d, (X + bw + 30, yy + 32), f"{round(val)}%", 56, 600, mix(PAGE, colr, a), "lm")
        text(d, (W / 2, 950), "Corrected mask put first. Per milling sequence 65%, range 43 to 85%", 28, 400, SUBTLE, "ma", alpha=seg(t, 5.6, 6.2))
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
        text(d, (W / 2, 900), "37 held-back lamella images, 3 model masks each. Bad: more than 0.4% of pixels wrong", 26, 400, SUBTLE, "ma", alpha=seg(t, 1.2, 1.8))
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
        for es, colr, lab, t0_ in ((rand, (160, 160, 160), "10 random images", 1.0), (judge_, BLUE, "10 the judge chose", 3.0)):
            fr = seg(t, t0_, t0_ + 1.8)
            if fr <= 0: continue
            pts = path(K, es, fr); d.line(pts, fill=colr, width=8, joint="curve")
            for k, e in zip(K, es):
                if px(k) <= pts[-1][0] + 1: d.ellipse((px(k) - 10, py(e) - 10, px(k) + 10, py(e) + 10), fill=colr)
            if fr >= 1:
                a = seg(t, t0_ + 1.8, t0_ + 2.3); yy = py(es[1])
                lbl = "3.1%" if colr == BLUE else "3.8%"  # 3.05 and 3.75, as the script rounds them
                text(d, (px(10) + 24, yy + (26 if colr == BLUE else -70)), f"{lbl}  {lab}", 34, 600, mix(PAGE, colr, a), "la")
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
        text(d, ((W - 300) // 2 + 90, 838), url, 44, 600, BLUE, "la", alpha=b)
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
            colr = mix(BLUE, AMBER, seg(t, 2.8 + n * 1.6, 3.4 + n * 1.6)) if n != 2 else mix(BLUE, AMBER, seg(t, 7.0, 7.6))
            text(d, (X - 40, y + 32), lab, 34, 500, INK if n != 3 else SUBTLE, "rm", alpha=a)
            d.rounded_rectangle((X, y, X + bw, y + 64), 12, fill=mix(PAGE, GREY_FILL, a))
            if g > 0: d.rounded_rectangle((X, y, X + bw * val / 100 * g, y + 64), 12, fill=mix(PAGE, colr, a))
            if g > 0:
                tx = X + bw * val / 100 * g + 12; tw_ = d.textlength(s_, font=font(36, 600))
                d.rectangle((tx, y + 8, tx + tw_ + 16, y + 56), fill=GREY_FILL if a > 0.99 else mix(PAGE, GREY_FILL, a))
                text(d, (tx + 8, y + 32), s_, 36, 600, mix(PAGE, colr, seg(g, 0.8, 1)), "lm")
        text(d, (W / 2, 990), "Lamella: how often the corrected mask comes first. The plain image fit we kept: 57% on the same test", 26, 400, SUBTLE, "ma", alpha=seg(t, 8.4, 9.0))
        v.put(c)
    v.close()


@clip
def c_4b_3d_order():
    """3D: how well judge v7 orders the given masks of each labelled volume (card.json): vesicles 0.98 (5 volumes, 8 masks each), placenta 0.96 (2 volumes, 10 masks)."""
    vs, vg = vesicle_slice(); ps, pg = placenta_slice()
    items = [(Image.fromarray(overlay(vs, vg.astype(int), {1: ONE}, 0.55)), "Brain tissue, vesicles", "0.98", "5 labelled volumes, 8 masks each"),
             (Image.fromarray(overlay(ps, pg.astype(int), {1: ONE}, 0.28)), "Placenta", "0.96", "2 labelled volumes, 10 masks each")]
    v = Video("4b_3d_order", 7.0)
    for t, _ in v:
        c = page(); d = ImageDraw.Draw(c)
        for n, (im, name, val, sub) in enumerate(items):
            x = 200 + n * 820; a = seg(t, 0.2 + 0.4 * n, 0.9 + 0.4 * n); b = seg(t, 1.6 + 0.4 * n, 2.6 + 0.4 * n)
            card(c, im, (x, 180 + int(30 * (1 - a))), (700, 480 if n else 480), alpha=a)
            text(d, (x + 350, 700), name, 34, 600, INK, "ma", alpha=a)
            text(d, (x + 350, 760), f"{float(val) * b:.2f}", 96, 600, BLUE, "ma", alpha=b)
            text(d, (x + 350, 880), sub, 28, 400, SUBTLE, "ma", alpha=b)
        text(d, (W / 2, 990), "How well the judge's order of the masks matches their true order (1 = the same order)", 26, 400, SUBTLE, "ma", alpha=seg(t, 3.2, 3.8))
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
    cols = {"accept": ("Accepted", GREEN, 90), "review": ("To a person, worst first", BLUE, 980), "reject": ("Sent back", RED, 1560)}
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
    for n, (lab, colr) in enumerate([("A", BLUE), ("B", SUBTLE)]):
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
            d.line(xy, fill=BLUE if i == 4 else (150, 150, 150), width=5, joint="curve")
            if p_ >= 1:
                (x1, y1), (x0, y0) = xy[-1], xy[-4]; u = np.array([x1 - x0, y1 - y0]); u /= np.linalg.norm(u) + 1e-9; nrm = np.array([-u[1], u[0]])
                tip = np.array([x1, y1]); d.polygon([tuple(tip + 10 * u), tuple(tip - 16 * u + 11 * nrm), tuple(tip - 16 * u - 11 * nrm)], fill=BLUE if i == 4 else (150, 150, 150))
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
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=BLUE)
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


if __name__ == "__main__":
    names = sys.argv[1:] or list(CLIPS)
    for n in names: CLIPS[n]()
