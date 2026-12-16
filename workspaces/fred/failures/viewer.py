"""The lamella failure viewer behind viewer.ipynb. Start it with start_viewer.bat, or open viewer.ipynb and run its one cell.

Scores files it can load (higher = better, all 132 dev images):
  JSON   {measure: {image: {"proofread": 1.2, "model_1": 0.9, ...}}}       by maker
         {measure: {image: [4 numbers]}}                                   in the shuffled order of workspaces/will/sweep-lamella (harness._perm)
  CSV    columns image, mask (proofread, model_1, ...), measure, score
Only the look half of split.csv is ever shown. The check half is only scored, and only when a version is logged.
"""
import functools
import html
import io
import json
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import ipywidgets as W
import numpy as np
import pandas as pd
from IPython.display import HTML, display
from PIL import Image
from scipy import ndimage as ndi
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "standalone"))
from per_class import DEV, MODELS, NAMES, ROOT, SEQ, key, read, rows

from help_text import HELP

MAKERS = ["proofread"] + MODELS
COLOURS = {1: (255, 160, 0), 2: (0, 150, 255), 3: (255, 0, 200), 4: (0, 200, 120)}      # background is left clear
CAUSES = ["", "Dark lamella top", "Pt border", "16 bit contrast", "Curtaining", "Charging or bright glow", "Label is ambiguous", "Masks nearly identical", "Other"]
JUDGE = "image fit with short border (judge version 5)"
BUILT_IN = {"Judge version 5": dict(measures=[JUDGE], one_piece=False), "One piece, then judge version 5": dict(measures=[JUDGE], one_piece=True)}
VFILE, LOG, TAGS = HERE / "versions.json", HERE / "versions_log.csv", HERE / "tags.csv"
REQUESTS = HERE.parent / "requests-for-will"

split = pd.read_csv(HERE / "split.csv")
LOOK_SEQ = set(split.sequence[split.half == "look"])
IS_LOOK = np.array([SEQ[i] in LOOK_SEQ for i in DEV])
SEQS = np.array([SEQ[i] for i in DEV])
BITS = dict(zip(split.sequence, split.bits))
BIG = split[split.failures >= 4].sort_values("failures", ascending=False)                  # sequences that can move a score on their own
CAUTION = "Gains under about 5 points are unproven at this sample size (21 sequences per half)."
DIFF = pd.read_csv(HERE / "differences.csv").set_index(["image", "model"])


# ---------------------------------------------------------------- scores and versions
def read_scores(path):
    """One scores file -> {measure: array (132 images x 4 makers)}. Complains in plain words if something is missing."""
    path = Path(path)
    if path.suffix == ".csv":
        t = pd.read_csv(path)
        if not {"image", "mask", "measure", "score"} <= set(t):
            raise ValueError("The CSV needs the columns image, mask, measure and score.")
        raw = {m: {i: dict(zip(h["mask"], h["score"])) for i, h in g.groupby("image")} for m, g in t.groupby("measure")}
    else:
        raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or not raw:
        raise ValueError("No measures found in this file.")
    out = {}
    for name, table in raw.items():
        missing = len(set(DEV) - set(table)) if isinstance(table, dict) else len(DEV)
        if missing:
            raise ValueError(f"'{name}' has no scores for {missing} of the {len(DEV)} dev images.")
        v = []
        for i in DEV:
            s = table[i]
            if not isinstance(s, dict):
                slots = np.array(list("ABCD"))[np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)]
                s = dict(zip([key[i][q] for q in slots], s))
            if set(s) != set(MAKERS):
                raise ValueError(f"'{name}', {i}: expected one score for each of {', '.join(MAKERS)}.")
            v.append([np.nan if s[m] is None else float(s[m]) for m in MAKERS])
        v = np.array(v)
        out[name] = np.where(np.isfinite(v), v, -1e300)
    return out


def from_file(path):
    """Measures of a loaded file, with the file in the name so nothing is overwritten."""
    return {f"{n} [{path.parent.name}/{path.name}]": v for n, v in read_scores(path).items()}


def total(measures, one_piece):
    """Image x maker. One measure: its own scores. Several: the average of the ranks. One piece: broken masks go last."""
    s = MEASURES[measures[0]] if len(measures) == 1 else np.mean([rankdata(MEASURES[m], axis=1) for m in measures], axis=0)
    if one_piece:
        bad = MEASURES["lamella in one piece"] < 0
        s = np.where(bad & ~bad.all(1)[:, None], -np.inf, s)
    return s


def outcome(v):
    """For each image: the proofread mask's share of first place (ties share it), and the number of the wrong mask on top (0 = none)."""
    s = total(v["measures"], v["one_piece"])
    top = s == s.max(1, keepdims=True)
    return top[:, 0] / top.sum(1), np.where(top[:, 1:].any(1), top[:, 1:].argmax(1) + 1, 0)


def rate(credit, use):
    """Per image, then with each milling sequence counted once."""
    return credit[use].mean(), pd.Series(credit[use]).groupby(SEQS[use]).mean().mean()


def read_log():
    return pd.read_csv(LOG) if LOG.exists() else pd.DataFrame(columns=["version"])


def log_version(name):
    v = VERSIONS[name]
    credit, _ = outcome(v)
    (a, b), (c, d) = rate(credit, IS_LOOK), rate(credit, ~IS_LOOK)
    r = pd.DataFrame([dict(time=f"{datetime.now():%Y-%m-%d %H:%M}", version=name, measures=" + ".join(v["measures"]), one_piece_rule=v["one_piece"],
                           look_per_image=round(a, 4), look_per_sequence=round(b, 4), check_per_image=round(c, 4), check_per_sequence=round(d, 4))])
    r.to_csv(LOG, mode="a", header=not LOG.exists(), index=False, encoding="utf-8")


def read_tags():
    """The latest tag of each image and version. tags.csv itself keeps every earlier one."""
    if not TAGS.exists():
        return pd.DataFrame(columns=["time", "image", "sequence", "version", "pick", "cause", "note"])
    return pd.read_csv(TAGS, keep_default_na=False).drop_duplicates(["image", "version"], keep="last")


MEASURES = read_scores(HERE / "base_measures.json")
for _n, _v in read_scores(ROOT / "workspaces/will/sweep-lamella/scores.json").items():
    MEASURES[f"{_n} (Will, 15 Dec)"] = _v
VERSIONS, SOURCE = dict(BUILT_IN), {}                                    # SOURCE: which file a loaded measure came from
for _name, _v in (json.loads(VFILE.read_text(encoding="utf-8")) if VFILE.exists() else {}).items():
    for _f in set(_v["files"].values()):
        if (ROOT / _f).exists():
            MEASURES.update(from_file(ROOT / _f))
    if all(m in MEASURES for m in _v["measures"]):                       # skipped if its scores file has gone
        VERSIONS[_name] = _v
        SOURCE.update(_v["files"])
for _n in BUILT_IN:
    if _n not in set(read_log().version):
        log_version(_n)


# ---------------------------------------------------------------- pictures
@functools.lru_cache(12)
def load(i):
    if SEQ[i] not in LOOK_SEQ:
        raise ValueError("This image is in the check half, so it is never shown.")
    a = read(rows[i]["image"]).astype(np.float32)
    lo, hi = np.percentile(a, [1, 99])
    return (np.clip((a - lo) / (hi - lo + 1e-9), 0, 1) * 255).astype(np.uint8), {key[i][s]: read(rows[i][f"label_{s}"]).astype(np.uint8) for s in "ABCD"}


@functools.lru_cache(64)
def places(i, who):
    """The five biggest connected patches where the pick and the proofread mask differ, thin border wobble ignored."""
    _, m = load(i)
    lab, n = ndi.label(ndi.binary_opening(m[who] != m["proofread"], np.ones((3, 3))))
    size = np.bincount(lab.ravel(), minlength=n + 1)
    size[0] = 0
    out = []
    for q in np.argsort(-size)[:5]:
        if size[q] < 30:
            break
        ys, xs = np.nonzero(lab == q)
        a, b = divmod(int(np.bincount(m["proofread"][ys, xs] * 5 + m[who][ys, xs]).argmax()), 5)
        out.append((f"{len(out) + 1}. {size[q]:,} px: {NAMES[a]} marked as {NAMES[b]}", (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1)))
    return out


def crop_box(box, shape, margin):
    """Grow the box by a margin and to the picture's own shape, and keep it inside the picture."""
    h, w = shape
    y0, y1, x0, x1 = box
    ch = min(h, max(y1 - y0 + 2 * margin, (x1 - x0 + 2 * margin) * h / w, 80))
    cw = ch * w / h
    y, x = int(np.clip((y0 + y1) / 2 - ch / 2, 0, h - ch)), int(np.clip((x0 + x1) / 2 - cw / 2, 0, w - cw))
    return slice(y, y + int(ch)), slice(x, x + int(cw))


def jpeg(rgb, width=900):
    """JPEG, not PNG: writing four PNGs took over a second a click."""
    im = Image.fromarray(rgb)
    im = im.resize((width, round(width * im.height / im.width)), Image.NEAREST if im.width < width else Image.BILINEAR)
    f = io.BytesIO()
    im.save(f, "JPEG", quality=90, subsampling=0)
    return f.getvalue()


@functools.lru_cache(400)
def panel(i, kind, box, margin, bright, who=None, opacity=0.0, material=None):
    """One finished picture. Kept in memory, so a click redraws only what changed.  kind: mask (who = None shows the bare image) or difference."""
    img, m = load(i)
    c = (slice(None), slice(None)) if box == "whole" else crop_box(box, img.shape, margin)
    grey = np.repeat(255 * (np.arange(256) / 255) ** (1 / bright), 3).reshape(1, 256, 3)      # brightness level -> colour
    if kind == "mask":
        layer = m[who][c] if who else np.zeros_like(img[c])
        table = np.repeat(grey, 5, 0)
        for k, colour in COLOURS.items():
            table[k] = (1 - opacity) * table[k] + opacity * np.array(colour)
    else:                                                                                        # 0 same, 1 amber, 2 only in the pick, 3 only in the proofread mask
        pick, proof = m[who][c], m["proofread"][c]
        table = np.concatenate([grey * 0.75] + [np.full((1, 256, 3), q, float) for q in ((255, 190, 0), (255, 50, 50), (60, 130, 255))])
        if material == "All materials":
            layer = (pick != proof).astype(np.uint8)
        else:
            k = next(k for k, n in NAMES.items() if n == material)
            layer = np.where(pick == k, np.where(proof == k, 0, 2), np.where(proof == k, 3, 0))
    return jpeg(table.astype(np.uint8).reshape(-1, 3).take(layer.astype(np.intp) * 256 + img[c], axis=0))


def split_html():
    """What is in each half, and where the sequences with the most failures are."""
    cell = "<td style='padding:1px 12px;text-align:center'>"
    line = lambda h, name: (lambda g: f"<tr><td>{name}</td>{cell}{len(g)}</td>{cell}{g.images.sum()}</td>{cell}{(g.bits == 16).sum()} ({g.images[g.bits == 16].sum()} images)</td>{cell}{g.failures.sum()}</td>{cell}"
                            + ", ".join(f"{r.sequence} ({r.failures} of {r.images})" for _, r in BIG[BIG.half == h].iterrows()) + "</td></tr>")(split[split.half == h])
    head = "".join(f"<th style='padding:1px 12px'>{x}</th>" for x in ("", "Sequences", "Images", "16 bit sequences", "Version 5 failures", "Sequences with the most failures"))
    return f"<details><summary style='cursor:pointer'>What is in each half?</summary><table><tr>{head}</tr>{line('look', 'Your half')}{line('check', 'Check half')}</table></details>"


def help_html():
    column = lambda title, items: (f"<div style='flex:1;min-width:300px'><h4 style='margin:4px 0'>{title}</h4>"
                                   + "".join(f"<p style='margin:5px 0;line-height:1.35'><b>{a}:</b> {b}</p>" for a, b in items) + "</div>")
    return ("<div style='display:flex;flex-wrap:wrap;gap:24px;background:#f3f7fb;color:#111;padding:12px 18px;border-radius:8px'>"
            + "".join(column(*h) for h in HELP) + "</div>")


# ---------------------------------------------------------------- the screen
class Viewer:
    def __init__(self):
        box = lambda w, h=None: W.Layout(width=w, height=h)
        st = {"description_width": "initial"}
        drop = lambda label, options, width: W.Dropdown(options=options, description=label, style=st, layout=box(width))
        slide = lambda label, value, lo, hi, step: W.FloatSlider(value, min=lo, max=hi, step=step, description=label, style=st, continuous_update=False, layout=box("270px"))
        self.busy, self.shown, self.ahead = False, None, ThreadPoolExecutor(1)
        self.status, self.score, self.heading, self.facts, self.ranks, self.compare, self.preview, self.log = (W.HTML() for _ in range(8))
        self.help_button = W.ToggleButton(description="Help", icon="question-circle", button_style="info", layout=box("100px"))
        self.help = W.HTML(help_html(), layout=W.Layout(display="none"))
        # look at failures
        self.version = drop("Version", list(VERSIONS), "360px")
        self.which = drop("Show", ["Failures", "All in my half"], "190px")
        self.sequence = drop("Sequence", ["All"], "250px")
        self.bits = drop("Bit depth", ["All", "8 bit", "16 bit"], "160px")
        self.material = drop("Differs most in", ["All", "Pt", "lamella", "cracks", "vacuum"], "220px")
        self.image = drop("Image", [], "470px")
        self.prev = W.Button(description="Previous", icon="arrow-left", layout=box("110px"))
        self.next = W.Button(description="Next", icon="arrow-right", layout=box("110px"))
        self.zoom = drop("Zoom to", [("Whole image", "whole")], "470px")
        self.margin = slide("Space around it", 40, 0, 300, 20)
        self.opacity = slide("Mask opacity", 0.35, 0, 1, 0.05)
        self.bright = slide("Brighten", 1, 1, 4, 0.25)
        self.left_mask = drop("Mask shown", MAKERS, "230px")
        self.diff_material = drop("Difference in", ["All materials"] + list(NAMES.values()), "240px")
        self.panels = [W.Image(format="jpeg", layout=W.Layout(width="100%", margin="0")) for _ in range(4)]
        self.titles = [W.HTML() for _ in range(4)]
        self.cause = drop("Cause", CAUSES, "280px")
        self.note = W.Textarea(placeholder="What do you see? Why might the judge have chosen the wrong mask?", layout=box("620px", "62px"))
        self.save = W.Button(description="Save tag", icon="save", button_style="success", layout=box("110px"))
        # compare versions
        self.old, self.new = drop("From", list(VERSIONS), "380px"), drop("To", list(VERSIONS), "380px")
        self.new.value = list(VERSIONS)[1]
        # try a new version
        patterns = ("workspaces/fred/failures/scores/*", "workspaces/will/**/*scores*.json", "workspaces/will/**/*scores*.csv", "shared/compute/results/**/*scores*")
        found = sorted({p.relative_to(ROOT).as_posix() for pat in patterns for p in ROOT.glob(pat) if p.suffix in (".json", ".csv")})
        self.file = W.Combobox(options=found, placeholder="Choose or paste a scores file", ensure_option=False, layout=box("520px"))
        self.load_button = W.Button(description="Load scores", icon="upload", layout=box("130px"))
        self.pick_measures = W.SelectMultiple(options=list(MEASURES), rows=12, layout=box("520px"))
        self.use_piece = W.Checkbox(False, description="Apply the one piece rule first", indent=False)
        self.name = W.Text(placeholder="Name for this version", layout=box("300px"))
        self.add = W.Button(description="Save and log", icon="check", button_style="success", layout=box("130px"))
        # send to Will
        self.send_images = W.SelectMultiple(rows=9, layout=box("620px"))
        self.idea = W.Textarea(placeholder="The measure you want Will to try, in your own words", layout=box("620px", "90px"))
        self.send = W.Button(description="Send to Will", icon="paper-plane", button_style="warning", layout=box("140px"))

        self.size = drop("Picture size", [("Small, four across", "25%"), ("Large, two across", "50%")], "230px")
        self.frames = [W.VBox([t, p], layout=W.Layout(width="25%", padding="2px", overflow="hidden")) for t, p in zip(self.titles, self.panels)]
        pictures = W.HBox(self.frames, layout=W.Layout(flex_flow="row wrap", overflow="hidden"))
        chips = " ".join(f"<span style='background:rgb{c};color:#111;padding:1px 8px;border-radius:4px;margin-right:4px'>{NAMES[k]}</span>" for k, c in COLOURS.items())
        look = W.VBox([W.HBox([self.which, self.sequence, self.bits, self.material]), W.HBox([self.image, self.prev, self.next]), self.heading, self.facts,
                       W.HBox([self.zoom, self.margin, self.size]), W.HBox([self.opacity, self.bright, self.left_mask, self.diff_material]), pictures,
                       W.HTML(f"Mask colours: {chips} (background is clear). In the difference picture, <b style='color:#d22'>red</b> is only in the pick and "
                              "<b style='color:#26c'>blue</b> is only in the proofread mask."),
                       W.HBox([self.cause, self.note, self.save]), W.HTML("<h4 style='margin:8px 0 2px'>How each measure ranked the masks</h4>"), self.ranks])
        make = W.VBox([W.HTML("<b>1. Optional: load new scores</b>"), W.HBox([self.file, self.load_button]),
                       W.HTML("<b>2. Choose measures</b> (hold Ctrl to choose several)"), W.HBox([self.pick_measures, W.VBox([self.use_piece, self.preview])]),
                       W.HTML("<b>3. Save it and score it on both halves</b>"), W.HBox([self.name, self.add]), self.log])
        ask = W.VBox([W.HTML("<b>Images to include</b> (hold Ctrl to choose several). Tagged images are chosen for you."), self.send_images, self.idea, self.send])
        self.tabs = W.Tab([look, W.VBox([W.HBox([self.old, self.new]), self.compare]), make, ask], titles=["Look at failures", "Compare versions", "Try a new version", "Send to Will"])
        self.root = W.VBox([W.HBox([self.version, self.help_button, self.score]), W.HTML(f"<i>{CAUTION}</i>{split_html()}"), self.help, self.status, self.tabs])

        def on(widgets, f, trait="value"):
            for w in widgets:
                w.observe(self.safe(f), trait)
        on([self.help_button], lambda: setattr(self.help.layout, "display", "block" if self.help_button.value else "none"))
        on([self.version, self.sequence, self.bits, self.material, self.which], self.relist)
        on([self.image], lambda: (self.store(), self.open_image()))
        on([self.zoom, self.margin, self.opacity, self.bright, self.left_mask, self.diff_material], self.draw)
        on([self.size], lambda: [setattr(f.layout, "width", self.size.value) for f in self.frames])
        on([self.old, self.new], self.show_compare)
        on([self.pick_measures, self.use_piece], self.show_preview)
        on([self.tabs], self.fill_send, "selected_index")
        for button, f in ((self.prev, lambda: self.step(-1)), (self.next, lambda: self.step(1)), (self.save, lambda: self.store(True)), (self.add, self.add_version),
                          (self.load_button, self.load_scores), (self.send, self.write_request)):
            button.on_click(self.safe(f))
        self.relist()
        self.show_compare()
        self.show_log()
        self.show_preview()

    def safe(self, f):
        """Every click goes through here, so a problem is shown on screen instead of vanishing."""
        def g(_=None):
            if self.busy:
                return
            try:
                f()
            except Exception as e:
                detail = "" if isinstance(e, ValueError) else f"<details><summary>Details for Claude</summary><pre>{html.escape(traceback.format_exc())}</pre></details>"
                self.say(html.escape(str(e)) + detail, "#b00020")
        return g

    def say(self, text, colour="#0a7a3d"):
        self.status.value = f"<b style='color:{colour}'>{text}</b>"

    def quietly(self, f):
        """Change boxes without setting off their own clicks."""
        self.busy = True
        try:
            f()
        finally:
            self.busy = False

    # ---- look at failures
    def relist(self):
        self.store()
        v = VERSIONS[self.version.value]
        self.credit, self.picks = outcome(v)
        self.totals = total(v["measures"], v["one_piece"])
        a, b = rate(self.credit, IS_LOOK)
        self.score.value = f"<span style='margin-left:12px'>Your half: proofread first in <b>{a:.0%}</b> of images, <b>{b:.0%}</b> per sequence. {int((self.credit[IS_LOOK] < 1).sum())} failures.</span>"
        tags = read_tags()
        tagged = set(tags.image[(tags.version == self.version.value) & ((tags.cause != "") | (tags.note != ""))])
        out = []
        for n, i in enumerate(DEV):
            if not IS_LOOK[n] or (self.which.value == "Failures" and self.credit[n] == 1):
                continue
            s, d = SEQ[i], DIFF.loc[(i, self.compared(n))]
            if self.sequence.value in ("All", s) and self.bits.value in ("All", f"{BITS[s]} bit") and self.material.value in ("All", d.material):
                out.append((s, i, f"{'✓ ' if i in tagged else ''}{i}, {s}, {BITS[s]} bit, {d.wrong:,} px differ"))
        out.sort()
        ids, keep = [i for _, i, _ in out], self.image.value
        bad = pd.Series(self.credit < 1).groupby(SEQS).agg(["sum", "size"]).loc[sorted(LOOK_SEQ)].sort_values("sum", ascending=False, kind="stable")

        def f():
            chosen = self.sequence.value
            self.sequence.options = [("All", "All")] + [(f"{s}: {r['sum']} of {r['size']} failed", s) for s, r in bad.iterrows()]
            self.sequence.value = chosen
            self.image.options = [(t, i) for _, i, t in out]
            self.image.value = keep if keep in ids else (ids[0] if ids else None)
        self.quietly(f)
        self.open_image()

    def compared(self, n):
        """The wrong mask to set beside the proofread one: the pick, or the runner up when the pick is right."""
        return MAKERS[self.picks[n]] if self.credit[n] < 1 else MAKERS[1 + int(np.argmax(self.totals[n, 1:]))]

    def step(self, d):
        ids = [i for _, i in self.image.options]
        if ids:
            self.image.value = ids[(ids.index(self.image.value) + d) % len(ids)]

    def open_image(self):
        i, self.shown = self.image.value, None
        if i is None:
            self.heading.value, self.facts.value, self.ranks.value = "", "No images match these filters.", ""
            for p, t in zip(self.panels, self.titles):
                p.value, t.value = b"", ""
            self.quietly(lambda: (setattr(self.cause, "value", ""), setattr(self.note, "value", "")))
            return
        n, (_, m) = DEV.index(i), load(i)
        family = [j for j in DEV if SEQ[j] == SEQ[i]]
        self.heading.value = (f"<div style='font-size:22px;font-weight:bold;margin:6px 0'>Sequence {SEQ[i]}, image {family.index(i) + 1} of {len(family)}"
                              f"<span style='font-size:15px;font-weight:normal;margin-left:14px'>{i}, {BITS[SEQ[i]]} bit</span></div>")
        self.who = self.compared(n)
        d = DIFF.loc[(i, self.who)]
        dice = []
        for k in range(1, 5):
            a, b = m[self.who] == k, m["proofread"] == k
            dice.append(f"{NAMES[k]} {2 * (a & b).sum() / (a.sum() + b.sum()):.3f}" if a.any() or b.any() else f"{NAMES[k]} not present")
        what = f"The pick is <b>{self.who}</b>" if self.credit[n] < 1 else f"The pick is right. Compared here with the runner up, <b>{self.who}</b>"
        tie = " (tied for first with the proofread mask)" if 0 < self.credit[n] < 1 else ""
        self.facts.value = (f"{what}{tie}. It differs from the proofread mask in {d.wrong:,} pixels ({d.wrong / m['proofread'].size:.2%} of the image), and {d.deep / max(d.wrong, 1):.0%} of those are "
                            f"more than 5 pixels from a border. Biggest difference: {d.biggest}. Dice: {', '.join(dice)}.")
        spots, tags = places(i, self.who), read_tags()
        old = tags[(tags.image == i) & (tags.version == self.version.value)]

        def f():
            self.zoom.options = [("Whole image", "whole")] + spots
            self.zoom.value, self.left_mask.value, self.diff_material.value = "whole", self.who, d.material
            self.cause.value = old.cause.iloc[-1] if len(old) and old.cause.iloc[-1] in CAUSES else ""
            self.note.value = str(old.note.iloc[-1]) if len(old) else ""
        self.quietly(f)
        self.shown = [i, self.version.value, self.who, self.cause.value, self.note.value]
        self.draw()
        self.show_ranks(n)
        ids = [j for _, j in self.image.options]
        after = ids[(ids.index(i) + 1) % len(ids)]
        self.ahead.submit(self.prepare, after, self.compared(DEV.index(after)), self.opacity.value, self.bright.value)

    @staticmethod
    def prepare(i, who, opacity, bright):
        """Get the next image's pictures ready in the background, so Next is instant. Must ask for exactly what draw() will."""
        places(i, who)
        view = ("whole", 0, bright)
        panel(i, "mask", *view), panel(i, "mask", *view, who, opacity), panel(i, "mask", *view, "proofread", opacity)
        panel(i, "difference", *view, who, 0.0, DIFF.loc[(i, who)].material)

    def draw(self):
        i = self.image.value
        if i is None:
            return
        view = (self.zoom.value, int(self.margin.value) if self.zoom.value != "whole" else 0, self.bright.value)
        shown, material, opacity = self.left_mask.value, self.diff_material.value, self.opacity.value
        pictures = [panel(i, "mask", *view), panel(i, "mask", *view, shown, opacity), panel(i, "mask", *view, "proofread", opacity), panel(i, "difference", *view, self.who, 0.0, material)]
        names = ["Image", shown + (" (the pick)" if shown == self.who and self.credit[DEV.index(i)] < 1 else ""), "proofread (right answer)", f"Where {self.who} differs: {material}"]
        for p, t, a, b in zip(self.panels, self.titles, pictures, names):
            p.value, t.value = a, f"<b>{b}</b>"

    def show_ranks(self, n):
        used = VERSIONS[self.version.value]["measures"]
        cell = "padding:2px 12px;text-align:center;"
        lines = []
        for name, v in [("This version", self.totals[n])] + [(m, MEASURES[m][n]) for m in used + [m for m in MEASURES if m not in used]]:
            r = rankdata(-v, method="min").astype(int)
            ties = [(r == k).sum() > 1 for k in r]
            colour = "#f7d4d4" if r[0] > 1 else "#fdf0c2" if ties[0] else "#c9efd3"
            lines.append(f"<tr{' style=font-weight:bold' if name == 'This version' else ''}><td style='padding:2px 12px'>{html.escape(name)}{' (used)' if name in used else ''}</td>"
                         + "".join(f"<td style='{cell}{f'background:{colour};color:#111' if q == 0 else ''}'>{k}{'=' if ties[q] else ''}</td>" for q, k in enumerate(r)) + "</tr>")
        head = "".join(f"<th style='{cell}'>{m}</th>" for m in MAKERS)
        self.ranks.value = ("<div>Rank 1 is best, and = means a tie. Green: this measure put the proofread mask first. Yellow: first, but tied. Red: not first.</div>"
                            f"<div style='max-height:330px;overflow:auto;border:1px solid #ccc'><table><tr><th style='padding:2px 12px;text-align:left'>Measure</th>{head}</tr>{''.join(lines)}</table></div>")

    def store(self, always_say=False):
        """Save the tag of the image on screen, if it changed."""
        if self.shown is None:
            return
        i, version, who, cause, note = self.shown
        changed = (cause, note) != (self.cause.value, self.note.value)
        if changed:
            r = pd.DataFrame([dict(time=f"{datetime.now():%Y-%m-%d %H:%M}", image=i, sequence=SEQ[i], version=version, pick=who, cause=self.cause.value, note=self.note.value)])
            r.to_csv(TAGS, mode="a", header=not TAGS.exists(), index=False, encoding="utf-8")
            self.shown[3:] = [self.cause.value, self.note.value]
        if changed or always_say:
            self.say(f"Saved the tag for {i}.")

    # ---- compare versions
    def show_compare(self):
        a, b = (outcome(VERSIONS[w.value])[0] for w in (self.old, self.new))
        up, down = b > a, b < a
        cell = "<td style='padding:2px 14px;text-align:center'>"
        row = lambda label, use: (f"<tr><td>{label}</td>" + "".join(f"{cell}{x:.0%} to {y:.0%}</td>" for x, y in zip(rate(a, use), rate(b, use))) + f"{cell}{(up & use).sum()}</td>{cell}{(down & use).sum()}</td></tr>")
        names = lambda q: ", ".join(f"{i} ({SEQ[i]})" for n, i in enumerate(DEV) if q[n] and IS_LOOK[n]) or "none"
        head = "".join(f"<th style='padding:2px 14px'>{h}</th>" for h in ("", "Per image", "Per sequence", "Fixed", "Broken"))
        self.compare.value = (f"<table><tr>{head}</tr>{row('Your half', IS_LOOK)}{row('Check half', ~IS_LOOK)}</table>"
                              f"<p><b>Fixed in your half:</b> {names(up)}</p><p><b>Broken in your half:</b> {names(down)}</p><p><i>{CAUTION}</i></p><p>The check half shows counts only, so it stays a fair test.</p>")

    # ---- try a new version
    def show_preview(self):
        if not self.pick_measures.value:
            self.preview.value = "Choose at least one measure."
            return
        a, b = rate(outcome(dict(measures=list(self.pick_measures.value), one_piece=self.use_piece.value))[0], IS_LOOK)
        c, d = rate(outcome(BUILT_IN["Judge version 5"])[0], IS_LOOK)
        self.preview.value = f"On your half: proofread first in <b>{a:.0%}</b> of images, <b>{b:.0%}</b> per sequence.<br>Judge version 5 gets {c:.0%} and {d:.0%}."

    def add_version(self):
        name, ms = self.name.value.strip(), list(self.pick_measures.value)
        if not name or not ms:
            raise ValueError("Give the version a name and choose at least one measure.")
        if name in VERSIONS:
            raise ValueError("That name is already used. Please choose another.")
        VERSIONS[name] = dict(measures=ms, one_piece=self.use_piece.value, files={m: SOURCE[m] for m in ms if m in SOURCE})
        saved = json.loads(VFILE.read_text(encoding="utf-8")) if VFILE.exists() else {}
        VFILE.write_text(json.dumps({**saved, name: VERSIONS[name]}, indent=1), encoding="utf-8")
        log_version(name)

        def f():
            for w in (self.version, self.old, self.new):
                keep = w.value
                w.options = list(VERSIONS)
                w.value = keep
            self.old.value, self.new.value, self.name.value = "Judge version 5", name, ""
        self.quietly(f)
        self.show_compare()
        self.show_log()
        self.say(f"Saved and logged '{html.escape(name)}'. Choose it at the top to see its failures.")

    def show_log(self):
        t, columns = read_log(), ("look_per_image", "look_per_sequence", "check_per_image", "check_per_sequence")
        cell = "style='padding:2px 10px;text-align:center'"
        head = "".join(f"<th {cell}>{h}</th>" for h in ("Your half, per image", "Your half, per sequence", "Check half, per image", "Check half, per sequence"))
        body = "".join(f"<tr><td>{html.escape(str(r.version))}</td>" + "".join(f"<td {cell}>{r[c]:.0%}</td>" for c in columns) + "</tr>" for _, r in t.iterrows())
        self.log.value = (f"<p style='margin:8px 0 2px'><b>Versions tried so far: {len(t)}.</b> The more you try, the more likely the best one is just lucky. {CAUTION}</p>"
                          f"<table><tr><th style='text-align:left'>Version</th>{head}</tr>{body}</table>")

    def load_scores(self):
        p = Path(self.file.value.strip().strip('"'))
        p = (p if p.is_absolute() else ROOT / p).resolve()
        if not p.is_file():
            raise ValueError("I cannot find that file.")
        new = from_file(p)
        MEASURES.update(new)
        SOURCE.update({n: p.relative_to(ROOT).as_posix() if ROOT in p.parents else str(p) for n in new})
        self.quietly(lambda: setattr(self.pick_measures, "options", list(new) + [m for m in MEASURES if m not in new]))
        self.show_preview()
        self.say(f"Loaded {len(new)} measure{'s' if len(new) > 1 else ''}. They are at the top of the list.")

    # ---- send to Will
    def fill_send(self):
        if self.tabs.selected_index != 3:
            return
        self.store()
        t = read_tags()
        t = t[(t.version == self.version.value) & ((t.cause != "") | (t.note != ""))].set_index("image")
        fail = [i for n, i in enumerate(DEV) if IS_LOOK[n] and self.credit[n] < 1]
        ids = sorted(set(fail) | set(t.index), key=lambda i: (i not in t.index, SEQ[i], i))
        self.send_images.options = [(f"{i}, {SEQ[i]}" + (f": {t.cause[i]}. {t.note[i]}"[:90] if i in t.index else ""), i) for i in ids]
        self.send_images.value = [i for i in ids if i in t.index]

    def write_request(self):
        ids, v = list(self.send_images.value), self.version.value
        if not ids or not self.idea.value.strip():
            raise ValueError("Choose at least one image and describe the measure you want.")
        t = read_tags()
        t = t[t.version == v].set_index("image")
        clean = lambda s: " ".join(str(s).replace("|", "/").split())
        table = []
        for i in ids:
            who = self.compared(DEV.index(i))
            d = DIFF.loc[(i, who)]
            table.append(f"| `{i}` | {SEQ[i]} | {BITS[SEQ[i]]} | {who} | {d.biggest} | {d.wrong:,} | {clean(t.cause[i]) if i in t.index else ''} | {clean(t.note[i]) if i in t.index else ''} |")
        used, now = VERSIONS[v], datetime.now()
        text = f"""# Request for Will: a lamella measure to try

{now:%Y-%m-%d %H:%M}, Fred, from the failure viewer (`workspaces/fred/failures/`). Status: waiting for Will.

## What to try

{self.idea.value.strip()}

## Where the current version goes wrong

Version: **{v}** ({' + '.join(used['measures'])}{', one piece rule first' if used['one_piece'] else ''}).

| Image | Sequence | Bits | Model mask compared | Biggest difference from proofread | Pixels | Fred's cause | Fred's note |
|---|---|---|---|---|---|---|---|
{chr(10).join(table)}

## What to send back

- A scores file for **all 132 dev images**, not only these. JSON: `{{measure: {{image: {{"proofread": score, "model_1": score, "model_2": score, "model_3": score}}}}}}`,
  higher = better. Name it `<something>_scores.json` in your workspace, so the viewer finds it.
- Please do not tune on the check half in `workspaces/fred/failures/split.csv`. Fred only looks at images from the look half.
- Never use the 37 holdout images.
"""
        REQUESTS.mkdir(exist_ok=True)
        p, n = REQUESTS / f"{now:%Y-%m-%d-%H%M}.md", 2
        while p.exists():
            p, n = REQUESTS / f"{now:%Y-%m-%d-%H%M}-{n}.md", n + 1
        p.write_text(text, encoding="utf-8")
        self.say(f"Written to {p.relative_to(ROOT).as_posix()}. It is only on your laptop. Ask Claude to push it so Will can see it.")


def show():
    v = Viewer()
    display(HTML("<style>body .jp-Notebook.jp-Notebook .jp-WindowedPanel-outer.jp-WindowedPanel-outer{padding-left:16px !important;padding-right:16px !important}</style>"), v.root)      # use the whole window
    return v
