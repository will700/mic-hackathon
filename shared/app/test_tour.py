# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["playwright", "pillow"]
# ///
"""Walks the tour in the Chrome that is on this computer, as different people would, and measures every tip:

    uv run shared/app/test_tour.py [--judge v5] [--size 1440] [--way first] [--out FOLDER]

It stops at the first thing that is wrong, with the step, the size of the window and the number. What it measures, T1 to T5, is in workspaces/yoel/tour/EXPECTED.md.
A picture of every step goes to data/_work/shots/tour, and those of one way on one sheet with the words of the tips: sheet.png."""
import argparse, json, os, pathlib, re, shutil, subprocess, tempfile, textwrap, time
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
ask = argparse.ArgumentParser()
ask.add_argument("--judge"); ask.add_argument("--url", help="the first page of the public demo, instead of the tool"); ask.add_argument("--size", type=int); ask.add_argument("--way"); ask.add_argument("--no-skip", action="store_true", help="without Skip and Escape at every step"); ask.add_argument("--channel", default="chrome")
ask.add_argument("--out", type=pathlib.Path, default=HERE.parents[1] / "data/_work/shots/tour")
args = ask.parse_args()
SIZES = [s for s in ((1280, 800), (1440, 900), (1920, 1080)) if args.size in (None, s[0])]

# Every frame: where the tip and the ring are, so that nothing can move and settle between two looks
RECORD = """() => { window.frames_ = []; window.floats_ = 0; const look = () => { const z = document.querySelector('.frame:not([hidden]) .zoom'), pins = document.querySelector('.frame .pins'); if (z && pins.childElementCount && +getComputedStyle(pins).opacity > .1 && Math.abs(new DOMMatrix(getComputedStyle(z).transform).a - z.parentElement.style.getPropertyValue('--k')) > .02) floats_ += 1; const t = document.querySelector('#tour'), r = (x) => { const b = x.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom].map((v) => Math.round(v * 2) / 2); };
  if (t && !t.hidden && !t.querySelector('.ring').hidden) { const el = TOUR[tour.i].on(), b = el && around(el, TOUR[tour.i].more?.()); if (el) frames_.push({ says: tour.shown, tip: r(t.querySelector('.tip')), ring: r(t.querySelector('.ring')), el: [b.left, b.top, b.right, b.bottom].map((v) => Math.round(v * 2) / 2), page: JSON.stringify([...document.querySelectorAll('#app .part, #app #list li')].map((x) => Math.round(x.getBoundingClientRect().top))), at: performance.now() }); } requestAnimationFrame(look); }; look(); }"""
# What of the page is covered in part by the tip, or crossed by the ring: every line of text, letter by letter, and in the panel every button, pin and scale
CUT = """() => {
  const box = document.querySelector('#tour'), tip = box.querySelector('.tip').getBoundingClientRect(), g = box.querySelector('.ring'), b = g.hidden ? null : g.getBoundingClientRect(), out = [], names = [];
  const seen = (x, n) => { const c = n.closest('.scroll')?.getBoundingClientRect(), t = c ? Math.max(x.top, c.top) : x.top, e = c ? Math.min(x.bottom, c.bottom) : x.bottom; return x.width > 2 && e - t > 2 && { left: x.left, right: x.right, top: t, bottom: e }; };
  const meet = (x, y, m) => x.left < y.right - m && x.right > y.left + m && x.top < y.bottom - m && x.bottom > y.top + m, whole = (x, y) => x.left >= y.left - 2 && x.right <= y.right + 2 && x.top >= y.top - 2 && x.bottom <= y.bottom + 2;
  const look = (x, what) => { if (!x) return; if (meet(x, tip, 1) && !whole(x, tip)) out.push(`the tip covers a part of "${what}"`); if (b) { const o = { left: b.left - 4, top: b.top - 4, right: b.right + 4, bottom: b.bottom + 4 }, i = { left: b.left, top: b.top, right: b.right, bottom: b.bottom }; if (meet(x, o, 4) && !whole(x, i)) out.push(`the ring runs through "${what}"`); } };
  for (const n of document.querySelectorAll('#app *')) if (n.checkVisibility()) for (const t of n.childNodes) if (t.nodeType === 3 && t.data.trim()) { const l = document.createRange(); l.selectNodeContents(t); for (const x of l.getClientRects()) look(seen(x, n), t.data.trim()); }
  for (const n of document.querySelectorAll('.panel button, .panel .pin, .panel .scale, .top .note')) if (n.getClientRects().length) { const x = seen(n.getBoundingClientRect(), n); if (x && meet(x, tip, 1) && !whole(x, tip)) out.push(`the tip covers a part of ${n.id || n.className}`); }
  for (const n of document.querySelectorAll('[data-tab]')) { const a = n.querySelector('b').getBoundingClientRect(), z = n.querySelector('.name').getBoundingClientRect(); look({ left: a.left, right: z.right, top: a.top, bottom: a.bottom }, n.textContent.trim()); }
  const said = [...box.querySelectorAll('h2, h2 + p')].map((x) => x.textContent).join(' ');
  for (const n of document.querySelectorAll('#app button, #app a, #app summary')) { const name = [...n.childNodes].filter((x) => x.tagName !== 'KBD').map((x) => x.textContent).join('').trim(), x = n.getBoundingClientRect(); if (!/[A-Za-z]/.test(name) || !x.width || (name === 'A' && !document.querySelector('[data-ab]'))) continue;
    if (b && new RegExp(`(^|[^\\w])${name.replace(/[^\\w ]/g, '.')}($|[^\\w])`).test(said) && !whole(x, { left: b.left - 4, top: b.top - 4, right: b.right + 4, bottom: b.bottom + 4 })) out.push(`the tip names the button ${name}, which is not in the ring`); }
  return [...new Set(out)];
}"""
NOW = """() => {
  const box = document.querySelector('#tour'); if (!box) return { over: true };
  const rect = (x) => { const b = x.getBoundingClientRect(); return { l: b.left, t: b.top, r: b.right, b: b.bottom }; }, tip = box.querySelector('.tip'), ring = box.querySelector('.ring');
  if (box.hidden) return { none: true, page: location.hash };
  const step = TOUR[tour.i], lost = ring.hidden, el = lost ? null : step.on(), parts = (s) => [...document.querySelectorAll(s)].filter((x) => x.getClientRects().length).map((x) => [s, rect(x)]);
  const inside = []; for (let x = el?.parentElement; x && x !== document.body; x = x.parentElement) if (/auto|scroll|hidden|clip/.test(getComputedStyle(x).overflow)) inside.push([x.className || x.tagName, rect(x)]);
  const a = el && around(el, step.more?.()), mid = a && { l: a.left, t: a.top, r: a.right, b: a.bottom }, own = el && rect(el), hit = el && document.elementFromPoint((own.l + own.r) / 2, (own.t + own.b) / 2);
  return { i: tour.i, lost, n: +tip.querySelector('p').textContent.split(' of ')[0], of: +tip.querySelector('p').textContent.split(' of ')[1], head: tip.querySelector('h2').textContent, text: tip.querySelector('h2 + p')?.textContent || '', tip: rect(tip), ring: rect(ring), el: mid,
    what: el && (el.id || el.dataset.do || el.className), radius: el && [parseFloat(getComputedStyle(ring).borderRadius), parseFloat(getComputedStyle(el).borderTopLeftRadius)], inside, cut: el && el.matches('button, a') && el.scrollWidth > el.clientWidth + 1, info: tour.info, hit: !!hit && (el.contains(hit) || hit.className === 'cover'), W: innerWidth, H: innerHeight,
    spare: [...parts('.answers'), ...parts('.keys'), ...parts('.pair'), ...parts('.outline.lit'), ...parts('.frame'), ...parts('.series > *'), ...parts('.panel .question'), ...parts('.panel .spot')], wide: document.documentElement.scrollWidth - innerWidth,
    tabs: Object.fromEntries([...document.querySelectorAll('[data-tab]')].map((b) => [b.dataset.tab, +b.querySelector('.sr').textContent])), red: document.querySelector('[data-look=error]')?.getAttribute('aria-checked') === 'true', words: [...document.querySelectorAll('#app button, #app a')].filter((x) => x.getClientRects().length).map((x) => x.textContent.trim()) };
}"""


def judged_by(name, to):
    """The whole tool once more, with another judge in the one line that names it: the sample always takes that one."""
    shutil.copytree(HERE, to / "shared/app", ignore=shutil.ignore_patterns("__pycache__", "demo", "dist", "node_modules", ".venv"))
    shutil.copytree(HERE.parent / "interface", to / "shared/interface")
    f = to / "shared/app/mask_inbox/judge/__init__.py"; text, n = re.subn(r'(?m)^DEFAULT = "[^"]+"', f'DEFAULT = "{name}"', f.read_text(encoding="utf-8")); assert n == 1
    f.write_text(text, encoding="utf-8")
    return to / "shared/app"


class Walk:
    def __init__(self, page, home, size, way, out):
        self.page, self.home, self.size, self.way, self.out, self.k, self.n, self.seen, self.clicks, self.tips, self.flip = page, home, size, way, out, 0, 0, None, 0, [], set()

    def wrong(self, why, s=None):
        self.page.screenshot(path=f"{self.out}/WRONG.png")
        raise SystemExit(f"WRONG  {self.way}, {self.size[0]} x {self.size[1]}, {f'step {s['n']} ({s['head']})' if s else 'no tip'}: {why}\n       {self.out}/WRONG.png")

    def now(self):
        """What is there once it holds still."""
        until, before = time.monotonic() + 60, None
        while time.monotonic() < until:
            if look := self.page.evaluate("tour.flip && ($('[data-look][aria-checked=true]')?.dataset.look || 'none')"):  # a picture that is there for a moment, without words. Asked in one go, as it changes meanwhile
                if look in ("mask", "before") and look not in self.flip and self.page.locator(".frame:not(.waiting)").count(): self.flip.add(look); self.shot({"none": True, "why": {"mask": "The mask, for a moment, and then the red over it", "before": "The mask before their answers, for a moment"}[look]})
                before = None; self.page.wait_for_timeout(100); continue
            s = self.page.evaluate(NOW); key = json.dumps({k: s.get(k) for k in ("tip", "ring", "head", "text", "over", "none", "page")})
            if key == before and (not s.get("none") or self.page.locator("[data-ab], .answers, .foot, [data-again]").count()):
                return s
            before = key; self.page.wait_for_timeout(260)
        self.wrong("it did not hold still for a minute")

    def measure(self, s):
        off = lambda a, b: max(0, min(a["r"], b["r"]) - max(a["l"], b["l"])) * max(0, min(a["b"], b["b"]) - max(a["t"], b["t"]))
        tip, ring, el, W, H = s["tip"], s["ring"], s["el"], s["W"], s["H"]
        if min(tip["l"], tip["t"], W - tip["r"], H - tip["b"]) < 0: self.wrong(f"T3: the tip is not whole in the window: {tip}", s)
        if s["n"] < self.n: self.wrong(f"the counter went back from {self.n} to {s['n']}", s)
        self.n = s["n"]
        if s["lost"]:
            if cut := self.page.evaluate(CUT): self.wrong(f"T3: {'; '.join(cut)}", s)
            return
        if W - max(tip["r"], ring["r"] + 4) < 11.5: self.wrong(f"T1: too near to the edge of the window: tip {W - tip['r']:.0f}, ring {W - ring['r'] - 4:.0f}", s)
        if s["n"] == 7 and abs(tip["r"] - ring["r"] - 4) > .6: self.wrong(f"T1: the ring and the tip do not end on one line: {ring['r'] + 4} and {tip['r']}", s)
        if cut := self.page.evaluate(CUT): self.wrong(f"T3: {'; '.join(cut)}", s)
        if min(ring["l"], ring["t"], W - ring["r"], H - ring["b"]) < 15.5: self.wrong(f"T1: the ring is cut by the window: {ring}", s)
        far = [el["l"] - ring["l"], el["t"] - ring["t"], ring["r"] - el["r"], ring["b"] - el["b"]]
        if max(far) - min(far) > .6 or min(far) < -4: self.wrong(f"T1: the ring is not at the same distance on all sides: {[round(x, 1) for x in far]}", s)
        if s["radius"][1] and abs(s["radius"][0] - s["radius"][1] - far[0]) > .6: self.wrong(f"T1: the corners do not fit: {s['radius']}", s)
        for name, b in s["inside"]:
            if el["l"] < b["l"] - 1 or el["t"] < b["t"] - 1 or el["r"] > b["r"] + 1 or el["b"] > b["b"] + 1: self.wrong(f"T2: {s['what']} is only half to be seen, as {name} cuts it: {el} in {b}", s)
        if s["what"] == "take" and (low := self.page.evaluate("Math.max(...[...document.querySelectorAll('.series li')].map((x) => x.getBoundingClientRect().bottom)) - document.querySelector('.series-foot').getBoundingClientRect().top")) > 1: self.wrong(f"T2: the buttons hide {low:.0f} pixels of the images they are about", s)
        if s["cut"]: self.wrong(f"T2: the words of {s['what']} are cut", s)
        grown = {k: v + (-4 if k in "lt" else 4) for k, v in ring.items()}
        if a := off(tip, grown): self.wrong(f"T3: the tip covers {a:.0f} pixels of what it speaks about", s)
        for name, b in s["spare"]:
            if (a := off(tip, b)) > 1: self.wrong(f"T3: the tip covers {a:.0f} pixels of {name}", s)
        if not s["hit"]: self.wrong(f"T7: {s['what']} cannot be pressed", s)
        if s["wide"] > 0: self.wrong(f"the page is {s['wide']} pixels too wide", s)
        # T4: from the first frame of this tip, everything is where it stays, as long as the thing itself does not move
        frames = [f for f in self.page.evaluate("frames_") if f["says"] == self.page.evaluate("tour.shown")]
        frames = frames[max([0, *(i + 1 for i, (a, b) in enumerate(zip(frames, frames[1:])) if b["at"] - a["at"] > 500)]):]  # the same words may have come before, with another answer in between: only this time counts
        for a, b in zip(frames, frames[1:]):
            if a["el"] == b["el"] and a["page"] == b["page"] and (a["ring"] != b["ring"] or a["tip"] != b["tip"]): self.wrong(f"T4: moved while nothing under it did: ring {a['ring']} to {b['ring']}, tip {a['tip']} to {b['tip']}", s)
        still = [f for f in frames if f["at"] > frames[0]["at"] + 400]
        if s["n"] > 1 and still and any(f["el"] != still[0]["el"] for f in still): self.wrong(f"T4: {s['what']} itself moved under the pointer, 0.4 s after the tip came: {still[0]['el']} to {still[-1]['el']}", s)
        if s["n"] == 3 and "mask" not in self.flip: self.wrong("it speaks of the mask, and did not show it", s)
        if "corrected" in s["head"] and "before" not in self.flip: self.wrong("it speaks of the corrected mask, and did not show the one before", s)
        if s["n"] == 5 and self.page.evaluate("floats_"): self.wrong(f"the numbers floated over the image for {self.page.evaluate('floats_')} frames, as it zoomed out", s)
        # T5: the words are true now
        said = f"{s['head']} {s['text']}"
        if s["n"] == 2:
            want = [s["tabs"]["accept"] + s["tabs"]["reject"], sum(s["tabs"].values()), s["tabs"]["review"]]
            if [int(x) for x in re.findall(r"\d+", said)] != want: self.wrong(f"T5: it says {said!r}, and the lists say {want}", s)
        if s["n"] == 7 and int(re.findall(r"\d+", said)[0]) != s["tabs"]["accept"]: self.wrong(f"T5: it says {said!r}, and the list says {s['tabs']['accept']}", s)
        if "Red" in said and not s["red"]: self.wrong("T5: it speaks of red, and the error map is not there", s)
        if (more := self.page.evaluate("document.querySelector('.foot .main')?.textContent || ''")) and "still open" in said and ("places" not in more and "place" in more) != ("places" not in said): self.wrong(f"T5: it says {said!r}, and the button says {more!r}", s)
        if hang := self.page.evaluate("(() => { const k = document.querySelector('.view .keys.at-image')?.getBoundingClientRect(), f = document.querySelector('.frame:not([hidden])')?.getBoundingClientRect(); return k?.width && f?.width ? Math.max(f.left - k.left, k.right - f.right, f.top - k.top, k.bottom - f.bottom) : 0; })()"):
            if hang > 0: self.wrong(f"T2: the key of the colours hangs {hang:.0f} pixels out of the image", s)
        for word in ("Before", "Export"):
            if word in said and word not in s["words"]: self.wrong(f"T5: it names {word}, and there is no button of that name", s)
        if "A or B" in said and not self.page.locator("[data-ab]").count(): self.wrong("T5: it names A and B, and they are not there", s)

    def follow(self, s):
        """T4: a scrolled page and another size of the window take the ring along."""
        w, h = self.size
        def follows(what):
            for _ in range(3):  # between two frames the page can be drawn again
                self.page.wait_for_timeout(120); x = self.page.evaluate(NOW)
                if not x.get("el"): return
                far = [x["el"]["l"] - x["ring"]["l"], x["el"]["t"] - x["ring"]["t"], x["ring"]["r"] - x["el"]["r"], x["ring"]["b"] - x["el"]["b"]]
                if max(far) - min(far) < .6: return
            self.wrong(f"T4: the ring did not follow {what}: {[round(f, 1) for f in far]}", s)
        for size in ((w - 90, h - 40), (w, h)):
            self.page.set_viewport_size({"width": size[0], "height": size[1]}); follows(f"the window to {size}")
        self.page.mouse.wheel(0, 60); follows("when the page was scrolled"); self.page.mouse.wheel(0, -60); self.page.wait_for_timeout(150); self.page.evaluate("frames_ = []")

    def shot(self, s, name=""):
        self.k += 1; f = self.out / f"{self.size[0]}-{self.way}-{self.k:02}{name}.png"; self.page.wait_for_timeout(200); self.page.screenshot(path=str(f))
        self.tips.append((f, f"{s['n']} of {s['of']}", s["head"], s["text"]) if not s.get("none") else (f, "", s.get("why", "They answer by themselves"), ""))

    def press(self, what, key=None):
        """As a person does it: not before the eye has been there, with the mouse on it, or with the key."""
        self.page.wait_for_timeout(450); self.clicks += 1
        if key: return self.page.keyboard.press(key)
        b = self.page.locator(what).first; b.wait_for(timeout=5000); r = b.bounding_box(); self.page.mouse.click(r["x"] + r["width"] / 2, r["y"] + r["height"] / 2)

    def draw(self):
        self.press("#own"); self.page.wait_for_timeout(500); self.shot({"none": True}, "-draw")
        b = self.page.locator(".frame .outline").first.bounding_box(); x, y, w, h = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2, max(12, b["width"] / 2), max(12, b["height"] / 2); m = self.page.mouse
        m.move(x - w, y - h); m.down(); [m.move(x + a * w, y + c * h, steps=4) for a, c in ((1, -1), (1, 1), (-1, 1), (-1, -1))]; m.up()
        self.press(".answers .answer")

    def answer(self, i):
        p, way = self.page, self.way
        if way == "draw" and p.locator("#own").count(): return self.draw()
        pick, keys = p.locator(".answers .answer"), way in ("keys", "detours")
        if way == "unsure" or way == "detours" and i == 2: return self.press("[data-say=unsure]", "u" if keys else None)
        j = {"first": 0, "second": 1, "keys": i % 2}.get(way, 0)
        return self.press(f".answers .answer:nth-child({j + 1})", pick.nth(j).locator("kbd").inner_text() if keys else None)

    def go(self, stop=None):
        p = self.page; p.set_viewport_size({"width": self.size[0], "height": self.size[1]}); p.goto("about:blank"); p.goto(self.home + "#/start"); p.evaluate("sessionStorage.clear(), localStorage.clear()"); p.locator("#try, [data-demo=tour]").first.click(); p.wait_for_function("() => document.querySelector('#tour')", timeout=20000); p.evaluate(RECORD)
        began, i, tries, open_, detour = time.monotonic(), 0, 0, 0, {"undo", "back", "reload", "away"} if self.way == "detours" else set()
        while tries < 60:
            tries += 1; s = self.now()
            if s.get("over"): break
            new = not s.get("none") and (s["n"], s["head"]) != self.seen
            if not s.get("none"):
                self.measure(s)
                if new: self.seen = s["n"], s["head"]; self.shot(s); self.follow(s); s = self.now()
                if stop == s["n"]: return s
            if s.get("none"):
                if p.locator("[data-pick]").count():
                    if "undo" in detour and p.locator("#undo").count(): detour.discard("undo"); self.press("#undo"); continue
                    self.shot(s); self.answer(i); i += 1; continue
                self.wrong(f"there is no tip, and nothing to answer, at {s['page']}")
            if s["lost"]: self.press("#tour-n"); continue
            if s["n"] == 1:  # it goes on by itself
                p.wait_for_function("() => tour.i > 0", timeout=90000); continue
            if s["n"] == 3 and "back" in detour: detour.discard("back"); p.go_back(); p.wait_for_timeout(900); s = self.now(); assert s["lost"], s; self.shot(s, "-back"); continue
            if s["n"] == 4 and "reload" in detour: detour.discard("reload"); p.reload(); p.wait_for_function("() => document.querySelector('#tour:not([hidden])')", timeout=20000); p.evaluate(RECORD); continue
            if s["n"] == 5 and "away" in detour: detour.discard("away"); p.evaluate("location.hash = '#/'"); p.wait_for_timeout(900); s = self.now(); assert s["lost"], s; continue
            if p.locator("#tour-n").count(): self.press("#tour-n", "Enter" if self.way == "keys" else None); continue
            if s["n"] == 4:
                if p.locator(".answers").count(): self.answer(i); i += 1
                else: self.press(".foot .main")
                continue
            if s["what"] == "take":
                if not p.evaluate("document.activeElement.matches('[data-n=\"0\"] input')"): self.wrong("the keyboard does not begin at the first tick box", s)
                if self.way == "keys":  # through the boxes and the pictures to the button
                    for _ in range(9):
                        if p.evaluate("document.activeElement.id") == "take": break
                        p.keyboard.press("Tab")
                    self.press("#take", "Enter")
                else: self.press("#take")
                continue
            if s["n"] in (5, 6):
                blue = p.locator(".foot .main"); more = blue.count() and not blue.get_attribute("data-do")
                if more and open_ < 1: open_ += 1; self.press(".foot .main"); continue  # look again once, and then decide
                self.press(".foot [data-do=corrected], .foot [data-do=accept]", "y" if self.way == "keys" else None); continue
            self.wrong("the walk does not know what to do here", s)
        if self.n != 7 or not s.get("over"): self.wrong(f"the tour ended at {self.n} of 7 after {tries} looks")
        assert not p.evaluate("document.querySelector('#app').inert") and p.evaluate("page_()") == "#/" and not p.evaluate("sessionStorage.getItem('tour') === 'true'")
        left = p.evaluate("[inRoute('accept').length, inRoute('review').length]"); print(f"ok  {self.way}, {self.size[0]} x {self.size[1]}: {self.clicks} presses, {i} answers, {time.monotonic() - began:.0f} s. Then {left[0]} accepted, {left[1]} need a person", flush=True)
        return self


def sheet(tips, to):
    """The pictures of one way on one sheet, with the words of each tip under it."""
    from PIL import Image, ImageDraw, ImageFont
    font = lambda n: ImageFont.load_default(n); w, gap, cols = 900, 36, 3; first = Image.open(tips[0][0]); h = round(first.height * w / first.width); rows = -(-len(tips) // cols); cell = h + 130
    out = Image.new("RGB", (cols * (w + gap) + gap, rows * cell + gap), "white"); d = ImageDraw.Draw(out)
    for k, (f, n, head, text) in enumerate(tips):
        x, y = gap + k % cols * (w + gap), gap + k // cols * cell; out.paste(Image.open(f).convert("RGB").resize((w, h), Image.LANCZOS), (x, y)); d.rectangle((x - 1, y - 1, x + w, y + h), outline="#bbb")
        d.text((x, y + h + 10), f"{n}   {head}" if n else f"No tip. {head}", font=font(24), fill="black"); d.text((x, y + h + 44), textwrap.fill(text, 76), font=font(20), fill="#555")
    out.save(to)


work = pathlib.Path(tempfile.mkdtemp()); app = judged_by(args.judge, work) if args.judge else HERE
out = args.out / (args.judge or ("demo" if args.url else "")); out.mkdir(parents=True, exist_ok=True)
tool = None if args.url else subprocess.Popen(["uv", "run", "-q", str(app / "run.py"), "--no-browser", "--port", "0"], stdout=subprocess.PIPE, encoding="utf-8", env={**os.environ, "XDG_CONFIG_HOME": str(work)})
try:
    home = args.url or next(line for line in tool.stdout if "open at" in line).split()[-1]
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel=args.channel); page = b.new_page(); odd = []
        page.on("pageerror", lambda e: odd.append(str(e))); page.on("console", lambda m: m.type == "error" and odd.append(m.text))
        for size in SIZES:
            for way in ("first", "second", "unsure", "draw", "detours", "keys"):
                if args.way in (None, way):
                    [f.unlink() for f in out.glob(f"{size[0]}-{way}-[0-9]*.png")]  # those of the last run
                    walk = Walk(page, home, size, way, out).go()
                    if size[0] == 1440 and way == "first": sheet(walk.tips, out / "sheet.png")
        if not args.way and not args.no_skip:  # Skip, and Escape, at every step
            for n in range(1, 8):
                for how in ("Escape", "#tour-x"):
                    Walk(page, home, SIZES[0], "first", pathlib.Path(tempfile.mkdtemp())).go(stop=n)
                    if how == "#tour-x" and n == 7: continue
                    page.keyboard.press("Escape") if how == "Escape" else page.locator(how).click(); page.wait_for_timeout(300)
                    assert not page.locator("#tour").count() and not page.evaluate("document.querySelector('#app').inert"), (n, how)
                    page.reload(); page.locator(".top").wait_for(); page.wait_for_timeout(500); assert not page.locator("#tour").count(), f"it came back after {how} at step {n}"
            print("ok  Skip and Escape at every step", flush=True)
        assert not odd, odd
        b.close()
    judge = "of the demo" if args.url else json.loads(subprocess.run(["curl", "-s", f"{home}sample/api/state"], capture_output=True, text=True).stdout)["run"]["judge"]
    assert not args.judge or judge == args.judge, judge
    print(f"The tour holds, with judge {judge}. Pictures: {out}")
finally:
    if tool: tool.terminate(); tool.wait(20)
    shutil.rmtree(work, ignore_errors=True)
