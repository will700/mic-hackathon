# /// script
# requires-python = ">=3.11"
# dependencies = ["websocket-client"]
# ///
"""The dumb monkey: clicks, types, draws, reloads and pulls the plug at random, and checks after every step what must always hold.

    uv run workspaces/yoel/monkey/monkey.py                         400 steps on the sample images, a new seed
    uv run workspaces/yoel/monkey/monkey.py --seed 7 --steps 2000   the same run again
    uv run workspaces/yoel/monkey/monkey.py --on sample             in the sample page and the tour (also: run, volume)
    uv run workspaces/yoel/monkey/monkey.py --replay FILE.json      a saved failure, step by step
    uv run workspaces/yoel/monkey/monkey.py --replay FILE.json --shrink   cut it down to the fewest steps that still break it

Needs agent-browser (npm i -g agent-browser). It works on a copy in a temporary folder, in a headless browser of its own. Real mouse and
key events go in through the browser's own debugging line, so the page cannot tell them from a person's. Links that lead away are stopped,
and the computer's folder window is replaced by a stand-in, so nothing outside the page is touched. Every rule is in check()."""
import argparse, collections, csv, io, json, os, pathlib, random, shutil, subprocess, sys, tempfile, time, urllib.parse, urllib.request
import websocket

HERE = pathlib.Path(__file__).resolve().parent
APP = HERE.parents[2] / "shared/app"
BIG, PHONE = (1280, 800), (390, 844)
KEYS = {"Enter": 13, "Escape": 27, "Tab": 9, "Backspace": 8, "ArrowLeft": 37, "ArrowUp": 38, "ArrowRight": 39, "ArrowDown": 40, " ": 32}

# Runs in the page before the page's own code. Tells us each real click and key, what was under it, and each thing the page says to the tool.
SPY = r"""(() => {
  const tell = (x) => window.monkeyHears(JSON.stringify(x)); let n = 0, last = null, name = null, since = performance.now();
  const M = window.__monkey = { waiting: 0 };
  const now = () => document.querySelector('.top .strong')?.textContent ?? '';
  new MutationObserver(() => { if (now() !== name) { name = now(); since = performance.now(); } }).observe(document, { childList: true, subtree: true });
  const hear = (e) => {
    if (!e.isTrusted) return;
    const a = e.target.closest?.('a[href]');
    if (e.type === 'click' && a && (a.target === '_blank' || a.origin !== location.origin)) { e.preventDefault(); tell({ what: 'stopped', to: a.href }); }
    const t = e.target.closest?.('button,a,summary,input');
    last = { n: ++n + '@' + Math.round(performance.timeOrigin), type: e.type, key: e.key ?? '', repeat: !!e.repeat, detail: e.detail || 0, text: (t?.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 120), bold: t?.querySelector?.('b')?.innerText ?? '', data: { ...t?.dataset }, id: t?.id || '', off: !!t?.disabled, shown: now(), for: Math.round(performance.now() - since), note: document.querySelector('.note')?.innerText ?? '', question: document.querySelector('.question')?.innerText ?? '', hash: location.hash };
  };
  addEventListener('click', hear, true); addEventListener('keydown', hear, true);
  const real = window.fetch;
  window.fetch = async (url, o) => {
    const at = new URL(url, location.href).pathname, quiet = /api\/state/.test(at), id = Math.random();
    if (!quiet) M.waiting += 1;
    if (/api\/say/.test(at)) tell({ what: 'say', id, at, lines: JSON.parse(o.body).lines, cause: last });
    try {
      const r = await real(url, o);
      if (/api\/say/.test(at) || !r.ok) { const x = await r.clone().text(); tell({ what: 'heard', id, at, code: r.status, body: x.slice(0, 300) }); }
      return r;
    } catch (e) { tell({ what: 'heard', id, at, code: 0, body: String(e) }); throw e; }
    finally { if (!quiet) M.waiting -= 1; }
  };
})()"""

# What can be pressed now. Each gets a name that finds it again in a replay.
THINGS = r"""(() => { const seen = {}; window.__things = [...document.querySelectorAll('button,a[href],summary,input')].filter((x) => x.checkVisibility() && x.getBoundingClientRect().width);
  return __things.map((x) => { const d = { ...x.dataset }; let k = `${x.localName}#${x.id}|${JSON.stringify(d)}|${x.getAttribute('aria-label') || ''}`; if (k.length < 12 || x.localName === 'a') k += `|${x.getAttribute('href') || ''}|${x.innerText.trim().slice(0, 20)}`;
    seen[k] = (seen[k] ?? -1) + 1; return { k: `${k}~${seen[k]}`, main: x.matches('.main'), off: !!x.disabled }; }); })()"""

LOOK = r"""(() => {
  const out = [], W = innerWidth, seen = (x) => x.checkVisibility({ opacityProperty: true, visibilityProperty: true }), tag = (x) => `${x.localName}${x.id ? '#' + x.id : ''}${x.className?.trim ? '.' + x.className.trim().split(/\s+/).join('.') : ''}`;
  if (document.documentElement.scrollWidth > W + 1) out.push(['page wider than the window', `${document.documentElement.scrollWidth} in ${W}`]);
  const inside = (x, px, py) => { for (let p = x.parentElement; p; p = p.parentElement) { const s = getComputedStyle(p); if (s.overflow !== 'visible') { const b = p.getBoundingClientRect(); if (px < b.left + 1 || px > b.right - 1 || py < b.top + 1 || py > b.bottom - 1) return false; } } return true; };
  const floats = (x) => { for (let p = x; p; p = p.parentElement) if (/sticky|fixed/.test(getComputedStyle(p).position)) return true; return false; };
  for (const x of document.querySelectorAll('#app *, .tip *')) {
    const words = [...x.childNodes].filter((n) => n.nodeType === 3 && n.textContent.trim()); if (!words.length || !seen(x) || x.closest('svg,option')) continue;
    const s = getComputedStyle(x); if (s.overflow !== 'visible' && x.clientWidth > 2 && x.scrollWidth > x.clientWidth + 1 && s.textOverflow !== 'ellipsis' && s.overflowX === 'hidden') out.push(['text cut off', `${tag(x)}: ${x.innerText.slice(0, 40)}`]);
    const box = x.closest('button,.btn,.tip,.list li,.panel,.notice,header'); if (!box || s.position === 'absolute') continue;
    let cut = false; for (let p = x; p && p !== box.parentElement; p = p.parentElement) if (getComputedStyle(p).overflow !== 'visible') cut = true; if (cut) continue;
    const r = document.createRange(); r.selectNodeContents(words[0]); const a = r.getBoundingClientRect(), b = box.getBoundingClientRect();
    if (a.width && (a.right > b.right + 2 || a.left < b.left - 2)) out.push(['text runs out of its box', `${tag(x)} in ${tag(box)}: ${x.innerText.slice(0, 40)}`]);
  }
  if (!document.querySelector('.menu[open]') && !document.querySelector('#tour')) for (const x of document.querySelectorAll('button,a.btn')) {
    if (!seen(x) || x.matches('.pin')) continue; const b = x.getBoundingClientRect(), px = b.left + b.width / 2, py = b.top + b.height / 2;
    if (!b.width || px < 0 || py < 0 || px > W || py > innerHeight || !inside(x, px, py)) continue;
    const h = document.elementFromPoint(px, py); if (h && !x.contains(h) && !h.contains(x) && !floats(h)) out.push(['button lies under something', `${tag(x)} "${x.innerText.slice(0, 20)}" under ${tag(h)}`]);
  }
  return out; })()"""

PAGE = r"""(() => { const t = (s) => document.querySelector(s)?.innerText.replace(/\s+/g, ' ').trim() ?? null; return {
  url: location.href, words: document.querySelector('#app')?.innerText.trim().length || 0, ways: [...document.querySelectorAll('#app button, #app a[href], .tip button')].filter((x) => x.checkVisibility() && !x.disabled && x.getAttribute('aria-disabled') !== 'true').length,
  counts: Object.fromEntries([...document.querySelectorAll('[data-tab]')].map((b) => [b.dataset.tab, +b.querySelector('b').textContent])), h1: t('h1'), head: t('.panel .head'), shown: document.querySelector('.top .strong')?.textContent ?? null,
  rows: [...document.querySelectorAll('#list li')].map((x) => [x.dataset.id, x.querySelector('p')?.textContent ?? '']), off: !!document.querySelector('.off'), under: t('.under'), busy: [...document.querySelectorAll('button')].map((b) => b.innerText).find((x) => /Reading the files|Waiting for the folder/.test(x)) ?? null, bad: t('.note') }; })()"""


class Browser:
    """agent-browser starts it, we talk to it directly: one step takes a few milliseconds."""
    def __init__(self, downloads):
        self.run = lambda *a: subprocess.run(["agent-browser", *a], capture_output=True, text=True, timeout=90).stdout.strip()
        self.run("open", "about:blank")
        self.ws, self.n, self.events = websocket.create_connection(self.run("get", "cdp-url"), timeout=30, suppress_origin=True), 0, []
        self.call("Browser.setDownloadBehavior", {"behavior": "allow", "downloadPath": str(downloads)}, session=None)
        self.page = None

    def call(self, what, params=None, session="page"):
        self.n += 1
        me = self.n
        self.ws.send(json.dumps({"id": me, "method": what, "params": params or {}, **({"sessionId": self.session} if session else {})}))
        while True:
            x = json.loads(self.ws.recv())
            if x.get("id") == me:
                if "error" in x:
                    raise RuntimeError(f"{what}: {x['error']['message']}")
                return x["result"]
            if "method" in x:
                self.events.append(x)

    def fresh(self):
        """A new tab with no past."""
        if self.page:
            self.call("Target.closeTarget", {"targetId": self.page}, session=None)
        context = self.call("Target.createBrowserContext", {"disposeOnDetach": True}, session=None)["browserContextId"]
        self.page = self.call("Target.createTarget", {"url": "about:blank", "browserContextId": context}, session=None)["targetId"]
        self.session = self.call("Target.attachToTarget", {"targetId": self.page, "flatten": True}, session=None)["sessionId"]
        for x in ("Page", "Runtime", "Log", "Network"):
            self.call(f"{x}.enable")
        self.call("Network.setBlockedURLs", {"urls": ["https://*"]})  # nothing outside this computer
        self.call("Runtime.addBinding", {"name": "monkeyHears"})
        self.call("Page.addScriptToEvaluateOnNewDocument", {"source": SPY})
        self.events.clear()

    def js(self, code):
        r = self.call("Runtime.evaluate", {"expression": code, "returnByValue": True, "awaitPromise": True})
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"].get("exception", {}).get("description", "?")[:300])
        return r["result"].get("value")

    def mouse(self, kind, x, y, count=1, **more):
        self.call("Input.dispatchMouseEvent", {"type": kind, "x": x, "y": y, "button": "none" if kind in ("mouseMoved", "mouseWheel") and not more.get("buttons") else "left", "clickCount": count, **more})

    def click(self, x, y, times=1, gap=0):
        self.mouse("mouseMoved", x, y)
        for i in range(times):
            time.sleep(gap if i else 0)
            self.mouse("mousePressed", x, y, i + 1); self.mouse("mouseReleased", x, y, i + 1)

    def key(self, k, held=0):
        code = KEYS.get(k) or ord(k.upper())
        text = {"Enter": "\r"}.get(k, k if len(k) == 1 else "")
        for i in range(held + 1):
            self.call("Input.dispatchKeyEvent", {"type": "keyDown" if text else "rawKeyDown", "key": k, "windowsVirtualKeyCode": code, "autoRepeat": i > 0, **({"text": text} if text else {})})
            if held:
                time.sleep(.03)
        self.call("Input.dispatchKeyEvent", {"type": "keyUp", "key": k, "windowsVirtualKeyCode": code})


def python():
    """The Python that "uv run run.py" would use. Started directly, so that stopping it stops the app and not only uv."""
    subprocess.run(["uv", "sync", "-q", "--script", str(APP / "run.py")], check=True)
    return subprocess.run(["uv", "python", "find", "--script", str(APP / "run.py")], check=True, capture_output=True, text=True).stdout.strip()


class Tool:
    """The app, in a process of its own, on a copy of the data."""
    def __init__(self, work, port, on, base):
        self.work, self.port, self.on, self.p, self.at, self.python = work, port, on, None, 0, python()
        self.log = work / "server.log"
        stub = work / "bin"; stub.mkdir()
        self.folders = [work / "data", work / "empty", work / "data/masks", work / "data/results", work / "photos", work / "nowhere"]
        (work / "empty").mkdir(); (work / "photos").mkdir()
        for i in range(30):
            (work / f"photos/IMG_{i}.jpg").write_bytes(b"\xff\xd8 not for you")
        # The folder window of a Mac would open on the screen of whoever is working there. This one answers by itself
        pick = " ".join(f"'{f}'" for f in self.folders)
        (stub / "osascript").write_text(f"#!/bin/sh\nset -- {pick} cancel\nn=$(( $(cat '{work}/turn' 2>/dev/null || echo 0) % $# )); echo $((n+1)) > '{work}/turn'; shift $n\n[ \"$1\" = cancel ] && {{ echo 'User canceled. (-128)' >&2; exit 1; }}\necho \"$1\"\n")
        (stub / "osascript").chmod(0o755)
        if base and on != "sample":
            shutil.copytree(base, work / "data")
        else:
            shutil.copytree(APP / "mask_inbox/sample", work / "data")
        if on == "run":
            shutil.rmtree(work / "data/results", ignore_errors=True)
        elif (f := work / "data/results/run.json").exists():  # the results know which folder they are about
            f.write_text(json.dumps({**json.loads(f.read_text()), "folder": str(work / "data")}))

    def start(self):
        with open(self.log, "ab") as out:
            self.p = subprocess.Popen([self.python, str(APP / "run.py"), "--port", str(self.port), "--no-browser", "--workers", "2"], stdout=out, stderr=out, env={**os.environ, "PATH": f"{self.work / 'bin'}:{os.environ['PATH']}", "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(self.work), "XDG_CONFIG_HOME": str(self.work / "config")})
        for _ in range(300):
            try:
                self.state(); break
            except OSError:
                time.sleep(.1)
        else:
            raise SystemExit(f"The tool did not start:\n{self.log.read_text()[-2000:]}")
        if self.on == "sample":
            self.ask("sample", {})
        else:
            self.ask("open", {"folder": str(self.work / "data"), "object": "vesicle" if self.on == "volume" else "lamella"})
        while self.on != "run" and self.state(self.mine)["run"]["status"] == "running":
            time.sleep(.2)

    mine = property(lambda self: "/sample" if self.on == "sample" else "")

    def stop(self, hard=True):
        self.p.kill() if hard else self.p.terminate()
        self.p.wait(20)

    def ask(self, what, body=None, where=""):
        r = urllib.request.Request(f"http://127.0.0.1:{self.port}{where}/api/{what}", None if body is None else json.dumps(body).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(r, timeout=60) as f:
            return json.load(f)

    def state(self, where=""):
        return self.ask("state?since=0", where=where)

    def new_text(self):
        text = self.log.read_text(errors="replace"); new, self.at = text[self.at:], len(text)
        return new


def lines_of(f):
    return [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []


class Monkey:
    def __init__(self, seed, on, port, base, out):
        self.r, self.on, self.port, self.base, self.out, self.seed = random.Random(seed), on, port, base, out, seed
        self.ready = None
        self.found, self.work = collections.OrderedDict(), None  # rule -> how often, the first time
        self.out.mkdir(parents=True, exist_ok=True); (self.out / "downloads").mkdir(exist_ok=True)
        self.b = Browser(self.out / "downloads")

    def begin(self):
        self.end()
        self.work = pathlib.Path(tempfile.mkdtemp(prefix="monkey-")).resolve()
        self.tool = Tool(self.work, self.port, self.on, self.ready or self.base); self.tool.start()
        if self.on in ("folder", "volume") and not self.ready:  # judged once. Every later start takes it from here
            self.ready = self.out / f"judged-{os.getpid()}"; shutil.copytree(self.work / "data", self.ready)
        self.b.fresh(); self.size = BIG; self.resize(BIG)
        self.steps, self.says, self.causes, self.before, self.lost = [], {}, {}, {}, False
        self.go(f"http://127.0.0.1:{self.port}{self.tool.mine}/"); self.settle()
        self.b.events.clear(); self.tool.new_text(); self.ids = [c["id"] for c in self.tool.state(self.tool.mine)["cases"]]

    def end(self):
        if self.work:
            self.tool.stop(); shutil.rmtree(self.work, ignore_errors=True); self.work = None

    def go(self, url):
        self.b.call("Page.navigate", {"url": url}); self.wait_load()

    def wait_load(self):
        for _ in range(200):
            try:
                if self.b.js("document.readyState === 'complete' && !!window.__monkey"):
                    return
            except RuntimeError:
                pass
            time.sleep(.03)

    def resize(self, size):
        self.size = tuple(size)
        self.b.call("Emulation.setDeviceMetricsOverride", {"width": size[0], "height": size[1], "deviceScaleFactor": 1, "mobile": False})

    def settle(self, most=15):
        """Until the page has nothing under way. True if it got there."""
        end = time.time() + most
        while time.time() < end:
            try:
                if self.b.js("new Promise((r) => setTimeout(() => requestAnimationFrame(() => r(window.__monkey && __monkey.waiting === 0 && document.readyState === 'complete')), 25))"):
                    return True
            except RuntimeError:  # in the middle of a page change
                time.sleep(.05)
        return False

    # One thing a person might do. Returns what is needed to do it again
    def choose(self):
        r, things = self.r, self.b.js(THINGS) or []
        kinds = {"click": 46, "double": 6, "burst": 4, "anywhere": 6, "key": 14, "hold": 3, "drag": 4, "outline": 4, "wheel": 4, "resize": 2, "back": 4, "forward": 2, "reload": 2, "address": 2, "type": 2, "plug": .5, "undo": 3, "visit": 9}
        kind = r.choices(list(kinds), kinds.values())[0]
        W, H = self.size
        at = lambda: [round(r.random(), 3), round(r.random(), 3)]
        if kind in ("click", "double", "burst") and things:
            # What changes something gets more clicks than what only looks
            weigh = [0.2 if t["off"] else 6 if '"do"' in t["k"] or '"say"' in t["k"] or '"ab"' in t["k"] else 4 if t["main"] or "undo" in t["k"] or "note-do" in t["k"] else 3 if '"' in t["k"] else 1.5 if "missed" in t["k"] or "again" in t["k"] or "more" in t["k"] else 1 for t in things]
            pick = lambda: r.choices(things, weigh)[0]["k"]
            return {"do": kind, "on": pick() if kind != "burst" else [pick() for _ in range(r.randint(2, 6))], "at": [.3 + .4 * r.random(), .3 + .4 * r.random()], "times": r.choice((2, 2, 3)), "gap": r.choice((0, .05, .12, .2, .3))}
        if kind == "anywhere": return {"do": kind, "at": at(), "times": r.choice((1, 1, 2)), "gap": .15}
        if kind == "key": return {"do": kind, "keys": [r.choice([*"AABBCDIMUEPYYacimy0123459+-/?x", *KEYS]) for _ in range(r.choice((1, 1, 1, 3, 8)))]}
        if kind == "hold": return {"do": kind, "key": r.choice([*"ACMIUY12E", "Enter", "ArrowRight", "+", " "]), "n": r.randint(5, 40)}
        if kind == "drag": return {"do": kind, "from": at(), "to": at(), "n": r.randint(1, 12)}
        if kind == "outline": return {"do": kind, "shape": r.choice(("small", "small", "huge", "line", "dot", "out", "eight")), "at": [.25 + .5 * r.random(), .25 + .5 * r.random()], "say": r.random() < .8}
        if kind == "wheel": return {"do": kind, "at": at(), "by": r.choice((-900, -200, 120, 600, 3000)), "ctrl": r.random() < .3, "n": r.randint(1, 6)}
        if kind == "resize": return {"do": kind, "to": r.choice((BIG, PHONE, PHONE, (844, 390), (320, 568), (1920, 1080)))}
        if kind == "visit": return {"do": "address", "to": f"#/case/{urllib.parse.quote(r.choice(self.ids), safe='')}{r.choice(('', '/check', '/check'))}"}  # else it spends its life in the menus
        if kind == "address": return {"do": kind, "to": r.choice(("#/start", "#/", "#/case/nobody", "#/case/%E0%A4%A", "#/case/", "#", "#/case/broken/check", "#/case/img_0022/check", "#/case/img_0022/nonsense", "#/constructor", "#/case/__proto__"))}
        if kind == "type": return {"do": kind, "text": r.choice([*map(str, range(6)), "", " ", "../..", "~", "'", "\"{data}\"", "{data}", "{data}/", "{data}/masks", "{data}/results", "{empty}", "{photos}", "relative/path", "x" * 5000, "🧫é", "<img src=x onerror=alert(1)>"]), "enter": r.random() < .8}
        return {"do": kind}

    def spot(self, key):
        """Where the thing with this name is now, after scrolling to it as a person would."""
        at = self.find(key)
        if not at and '"note-do' not in key: self.missed.append(key)
        return at

    missed = []

    def find(self, key):
        return self.b.js(f"""(() => {{ {THINGS}; const all = {THINGS}, i = all.findIndex((x) => x.k === {json.dumps(key)}); if (i < 0) return null; const x = __things[i]; let b = x.getBoundingClientRect();
          if (b.top < 0 || b.bottom > innerHeight) {{ x.scrollIntoView({{ block: 'center', behavior: 'instant' }}); b = x.getBoundingClientRect(); }} return [b.left, b.top, b.width, b.height]; }})()""")

    def act(self, s):
        b, (W, H), do = self.b, self.size, s["do"]
        time.sleep(s.get("think", 0))
        if do in ("click", "double", "burst"):
            for k in s["on"] if do == "burst" else [s["on"]]:
                at = self.spot(k)
                if at:
                    b.click(at[0] + at[2] * s["at"][0], at[1] + at[3] * s["at"][1], s["times"] if do == "double" else 1, s["gap"])
                time.sleep(s["gap"] if do == "burst" else 0)
        elif do == "anywhere": b.click(s["at"][0] * W, s["at"][1] * H, s["times"], s.get("gap", 0))
        elif do == "key": [b.key(k) for k in s["keys"]]
        elif do == "hold": b.key(s["key"], s["n"])
        elif do == "drag":
            (x, y), (u, v), n = s["from"], s["to"], s["n"]
            b.mouse("mouseMoved", x * W, y * H); b.mouse("mousePressed", x * W, y * H)
            for i in range(n): b.mouse("mouseMoved", (x + (u - x) * (i + 1) / n) * W, (y + (v - y) * (i + 1) / n) * H, buttons=1)
            b.mouse("mouseReleased", u * W, v * H)
        elif do == "outline":
            at = self.spot("button#missed|{}|~0")
            if at: b.click(at[0] + 5, at[1] + at[3] / 2)
            else: b.key("D")
            self.settle(3)
            f = b.js("(() => { const x = document.querySelector('.frame')?.getBoundingClientRect(); return x && [x.left, x.top, x.width, x.height]; })()")
            if not f: return
            import math
            cx, cy, k = f[0] + f[2] * s["at"][0], f[1] + f[3] * s["at"][1], {"small": .06, "huge": .49, "out": .9, "eight": .15}.get(s["shape"], 0)
            if s["shape"] == "huge": cx, cy = f[0] + f[2] / 2, f[1] + f[3] / 2
            path = [(cx + f[2] * k * math.cos(a / 4), cy + f[3] * k * math.sin(a / (2 if s["shape"] == "eight" else 4))) for a in range(26)] if k else [(cx + i * (6 if s["shape"] == "line" else 0), cy) for i in range(12)]
            b.mouse("mousePressed", *path[0])
            for p in path: b.mouse("mouseMoved", *p, buttons=1)
            b.mouse("mouseReleased", *path[-1])
            if s["say"]: self.settle(3); b.key("1")
        elif do == "wheel": [b.mouse("mouseWheel", s["at"][0] * W, s["at"][1] * H, deltaX=0, deltaY=s["by"], modifiers=2 if s["ctrl"] else 0) for _ in range(s["n"])]
        elif do == "resize": self.resize(s["to"])
        elif do in ("back", "forward"):
            h = b.call("Page.getNavigationHistory"); to = h["currentIndex"] + (1 if do == "forward" else -1)
            if 0 <= to < len(h["entries"]) and h["entries"][to]["url"].startswith(f"http://127.0.0.1:{self.port}/"):  # never out of the app
                b.call("Page.navigateToHistoryEntry", {"entryId": h["entries"][to]["id"]}); time.sleep(.05); self.wait_load()
        elif do == "reload": b.call("Page.reload"); time.sleep(.05); self.wait_load()
        elif do == "address": b.js(f"location.hash = {json.dumps(s['to'])}; 0")
        elif do == "undo":
            for k in ("button#note-do|{}|~0", "button#undo|{}|~0"):
                if at := self.spot(k): b.click(at[0] + at[2] / 2, at[1] + at[3] / 2); break
        elif do == "type":
            at = self.spot("input#folder|{}|~0")
            if at:
                b.click(at[0] + 20, at[1] + at[3] / 2, 3); text = s["text"].format(data=self.work / "data", empty=self.work / "empty", photos=self.work / "photos") if "{" in s["text"] else s["text"]
                b.call("Input.insertText", {"text": text})
                if s["enter"]: b.key("Enter")
        elif do == "plug":  # the tool dies, the person goes on for a moment, then starts it again and opens the same folder
            self.tool.stop(); self.down = True; b.key("A"); time.sleep(.3)
            self.tool.start(); self.went = True

    def step(self, s, rules=True):
        self.steps.append(s); self.down = self.went = False
        was = self.said()
        try:
            self.act(s)
        except RuntimeError as e:  # the page changed under our hands. The check below says whether it is all right
            if "Cannot find context" not in str(e) and "navigated" not in str(e): raise
        calm = self.settle()
        return self.check(s, was, calm)

    def said(self):
        out = {}
        for where in ("", "/sample"):
            s = self.tool.state(where)
            if s["open"]: out[where] = (s["run"]["results"], {c["id"]: c.get("said", {}) for c in s["cases"]}, s["run"]["status"], s)
        return out

    # What must always hold
    def check(self, s, was, calm):
        bad, b = [], self.b
        say = lambda rule, more="": bad.append((rule, str(more)[:400]))
        if not calm: say("the page waits for ever", s)
        if self.tool.p.poll() is not None: say("the tool stopped by itself", self.tool.log.read_text()[-600:])
        if new := [x for x in self.tool.new_text().splitlines() if x.strip() and not x.startswith(("The inbox is open", "Leave this window", "Stopped", "Everything")) and "resource_tracker" not in x and "warnings.warn(" not in x]: say("the tool printed something", "\n".join(new)[-700:])
        if self.went: time.sleep(2.3); self.settle()  # the page asks every two seconds, so it may take that long to see that the tool is back
        events, b.events = b.events, []
        waiting = {}
        self.many = sum("\"what\":\"say\"" in e["params"]["payload"] for e in events if e["method"] == "Runtime.bindingCalled")  # after two in one step nobody can tell which did what
        for e in events:
            m, p = e["method"], e["params"]
            if m == "Runtime.exceptionThrown": say("error in the browser", p["exceptionDetails"].get("exception", {}).get("description", p["exceptionDetails"]["text"]))
            if m == "Runtime.consoleAPICalled" and p["type"] in ("error", "assert"): say("error in the browser", p["args"])
            if m == "Log.entryAdded" and p["entry"]["level"] == "error" and not self.down and "400 (Bad Request)" not in p["entry"]["text"]: say("failed call", f"{p['entry']['text']} {p['entry'].get('url')}")
            if m == "Page.javascriptDialogOpening": say("a dialog opened", p["message"]); b.call("Page.handleJavaScriptDialog", {"accept": True})
            if m == "Runtime.bindingCalled":
                x = json.loads(p["payload"])
                if x["what"] == "say": waiting[x["id"]] = x
                elif x["what"] == "heard":
                    ok = x["code"] == 200
                    if x["id"] in waiting:
                        y = waiting.pop(x["id"])
                        if ok: self.heard(y, was, say)
                        elif not self.down: say("not saved", f"{x['body']} {y['lines']} {y['cause']}")
                    elif not ok and not self.down and x["code"] != 400: say("failed call", x)
        now = self.said()
        for y in waiting.values():  # the page went away before it heard the answer. Saved or not, both are fine, but the file must say one of them
            where = "/sample" if y["at"].startswith("/sample") else ""
            path = now.get(where, was.get(where, [None]))[0]
            disk = lines_of(pathlib.Path(path) / "answers.jsonl") if path else []
            if len(disk) > len(self.says.get(path, [])): self.heard(y, was, say)
        for where, (path, said, status, state) in now.items():
            self.disk(pathlib.Path(path), state, say)
            if where in was and was[where][0] == path:
                mine = {l.get("case") for y in self.now_said for l in y["lines"]}
                for id, x in said.items():
                    if id in was[where][1] and x != was[where][1][id] and id not in mine: say("an image changed that nobody touched", f"{id}: {was[where][1][id]} -> {x}")
        self.now_said = []
        try: page = b.js(PAGE)
        except RuntimeError: self.settle(); page = b.js(PAGE)
        for _ in range(20):  # before the first answer of the tool there is nothing to show
            if page["words"] >= 20: break
            time.sleep(.2); page = b.js(PAGE)
        if not page["url"].startswith(f"http://127.0.0.1:{self.port}/"): say("the page left the app", page["url"])
        if page["words"] < 20: say("blank page", page)
        elif not page["ways"]: say("no way on", page)
        if page["busy"]: say("a button that waits for ever", page["busy"])
        if page["under"] and "could not be loaded" in page["under"]: say("the picture did not load", page["under"])
        where = "/sample" if "/sample/" in page["url"] else ""
        if where in now and now[where][2] != "running":
            for again in range(4):  # it hears about another window within two seconds
                wrong = self.page_is_disk(page, pathlib.Path(now[where][0]), now[where][3])
                if not wrong: break
                time.sleep(.9); page = b.js(PAGE)
            for w in wrong: say(*w)
        if self.size in (BIG, PHONE):
            for rule, what in b.js(LOOK): say(f"{rule} at {self.size[0]}: {what.split(':')[0].split(' under ')[0]}", what)
        for rule, more in bad: self.keep(rule, more)
        return bad

    answered = None  # the key of the last answer, if nothing was said since
    now_said, did = [], collections.Counter()  # did: so that nobody takes "every rule held" for more than it is

    def heard(self, y, was, say):
        """The tool took something down. Did the person really say that, and only that?"""
        where = "/sample" if y["at"].startswith("/sample") else ""
        c, lines = y["cause"], y["lines"]
        self.now_said = [*self.now_said, y]
        state = was.get(where)
        path = state[0] if state else self.tool.state(where)["run"]["results"]
        now_path = self.tool.state(where)["run"].get("results", path) if where or not self.down else path
        if path != now_path and not (pathlib.Path(path) / "answers.jsonl").exists(): path = now_path
        self.says.setdefault(path, []).extend(lines)
        kinds = [x["kind"] for x in lines]; self.did.update("Undo" if c and "Undo" in c["text"] else k for k in kinds)
        if not c: return say("said something without a click or key", lines)
        tell = f"{c['type']} {c['key'] or ''} \"{c['text']}\" on {c['shown']} after {c['for']} ms -> {json.dumps(lines, ensure_ascii=False)[:250]}"
        if c["n"] in self.causes and "mode" not in kinds: say("one click or key said two things", tell)
        self.causes[c["n"]] = True
        serious = "decision" in kinds
        if kinds.count("decision") > 1: say("one action made two decisions", tell)
        if c["repeat"]: say(f"a held key made {'a decision' if serious else 'an answer'}", tell)
        if c["detail"] > 1 and (serious or "answer" in kinds or "spot" in kinds): say(f"the second click of a double click made {'a decision' if serious else 'an answer'}", tell)
        if serious and c["type"] == "keydown" and c["key"].upper() == self.answered: say("the key that answered a question also made a decision", tell)
        self.answered = c["key"].upper() if c["type"] == "keydown" and "answer" in kinds else None
        undo = "Undo" in c["text"]
        for x in lines:
            if x["kind"] in ("answer", "decision", "spot") and not (c["note"].replace("\n", "") if "Undo decision" in c["text"] else c["shown"]).strip().startswith(x["case"][:20]): say("it wrote about another image than the one on screen", tell)
            if x["kind"] == "decision" and x["outcome"] == "accept" and not undo:
                if not (c["key"] in ("Y", "y") or "Accept" in c["text"] or "accept" in c["data"].get("do", "") or c["key"] in ("Enter", " ")): say("accepted without Accept", tell)
                if "mask " in c["text"] and f"mask {x['mask']}" not in c["text"]: say("accepted another mask than the button says", tell)
            if x["kind"] == "decision" and x["outcome"] == "reject" and not undo and not (c["key"] in (*"IiMm", "Enter", " ") or c["data"].get("do") == x["next_step"]): say("sent back without Send back", tell)
        # Undo must bring back what was
        for x in lines:
            if x["kind"] == "mode": continue
            id = x["case"], x["kind"] == "decision"
            if undo and "my decision" in c["text"]: self.before.pop((path, id), None); continue  # it opens the image again, whatever was decided before
            if undo and (path, id) in self.before:
                want, got = self.before.pop((path, id)), self.tool.state(where)
                got = next((z["said"] for z in got["cases"] if z["id"] == id[0]), None)
                if id[1]: want, got = ({k: v for k, v in (z or {}).items() if k in ("outcome", "mask", "next", "corrected")} for z in (want, got))  # answers given since stay
                clean = lambda z: json.dumps({k: v for k, v in (z or {}).items() if v not in ({}, None)} | ({"corrected": z["corrected"]["key"]} if z and z.get("corrected") else {}), sort_keys=True)
                if clean(want) != clean(got) and self.many == 1: say("Undo did not bring back what was", f"{id[0]}: wanted {clean(want)} got {clean(got)}")
            elif len([1 for z in self.now_said for l in z["lines"] if l.get("case") == id[0]]) > len([1 for l in lines if l.get("case") == id[0]]): self.before.pop((path, id), None)  # two things in one step: what was between them is not known
            elif not undo and state: self.before[path, id] = state[1].get(id[0], {})

    def disk(self, path, state, say):
        """The files against each other, and against what was said."""
        got, want = lines_of(path / "answers.jsonl"), self.says.get(str(path), [])
        if len(got) != len(want): say("answers.jsonl does not hold what was said", f"{len(got)} lines, {len(want)} said. Last: {got[-1:]} / {want[-1:]}"); self.says[str(path)] = [dict(x) for x in got]; return
        for g, w in zip(got[-12:], want[-12:]):
            if any(g.get(k) != w.get(k) for k in ("kind", "case", "outcome", "mask", "says") if k in w): say("answers.jsonl says something else", f"{g} / {w}")
        if state["run"]["status"] == "running": return
        mode = next((x["mode"] for x in reversed(got) if x["kind"] == "mode"), "balanced")
        last, touched = {}, {x.get("case") for x in got if x["kind"] in ("answer", "spot")}
        for x in got:
            if x["kind"] == "decision": last[x["case"]] = x
        f = path / "decisions.csv"
        if not f.exists(): return
        rows = {r["case"].removeprefix("'") if r["case"][:2] in ("'=", "'+", "'-", "'@") else r["case"]: r for r in csv.DictReader(io.StringIO(f.read_text()))}
        for c in state["cases"]:
            if c["status"] not in ("done", "failed"): continue
            r, x = rows.get(c["id"]), last.get(c["id"])
            if not r: say("decisions.csv misses an image", c["id"]); continue
            if x and x["outcome"] and x["files"] == c["files"]:
                if (r["outcome"], r["decided_by"], r["mask"]) != (x["outcome"], "person", str(x["mask"] or "")): say("decisions.csv does not hold what the person decided", f"{r} / {x}")
                if (r.get("corrected") or "") and not (path / r["corrected"]).exists(): say("a corrected mask is missing", r)
            elif r["decided_by"] == "person": say("decided by a person who did not decide", r)
            elif r["outcome"] == "accept" and c["verdict"][mode] != "accept": say("accepted, and nobody did", r)
            elif r["outcome"] != c["verdict"][mode] and not (c["id"] in touched and r["outcome"] == "review"): say("decisions.csv does not hold the tool's verdict", r)
        keep = {r["corrected"] for r in rows.values() if r.get("corrected")}
        extra = {str(x.relative_to(path)) for x in (path / "corrected").rglob("*") if x.is_file()} - keep if (path / "corrected").exists() else set()
        if extra: say("a corrected mask lies there that nobody accepted", extra)

    def page_is_disk(self, page, path, state):
        out, f = [], path / "decisions.csv"
        if not f.exists(): return out
        rows = {r["case"].removeprefix("'") if r["case"][:2] in ("'=", "'+", "'-", "'@") else r["case"]: r for r in csv.DictReader(io.StringIO(f.read_text()))}
        n = collections.Counter(r["outcome"] for r in rows.values())
        for k, v in page["counts"].items():
            if n[k] != v: out.append(("the page counts other than the files", f"{k}: page {v}, file {n[k]}"))
        for id, text in page["rows"]:
            r = rows.get(id)
            if r and r["decided_by"] == "person" and not (f"accepted mask {r['mask']}" in text if r["outcome"] == "accept" else "sent it back" in text): out.append(("a row says other than the files", f"{id}: {text} / {r}"))
            if r and r["decided_by"] != "person" and text.startswith("You "): 
                if "accepted mask" in text or "sent it back" in text: out.append(("a row says other than the files", f"{id}: {text} / {r}"))
        if page["shown"] and page["head"] and (r := rows.get(page["shown"])):
            yes = page["head"].startswith("You accepted"); no = page["head"].startswith("You sent this back")
            if yes != (r["decided_by"] == "person" and r["outcome"] == "accept") or no != (r["decided_by"] == "person" and r["outcome"] == "reject"): out.append(("the image's page says other than the files", f"{page['shown']}: {page['head']} / {r}"))
        return out

    def keep(self, rule, more):
        if rule not in self.found:
            f = self.out / f"{self.on}-{self.seed}-{len(self.found)}.json"
            f.write_text(json.dumps({"rule": rule, "what": more, "on": self.on, "seed": self.seed, "size": self.size, "steps": self.steps}, ensure_ascii=False, indent=0))
            self.found[rule] = [0, more, len(self.steps), f.name]
            print(f"  ! step {len(self.steps)}: {rule}\n      {more[:420]}", flush=True)
        self.found[rule][0] += 1

    def walk(self, n):
        self.begin()
        for i in range(n):
            self.step({**self.choose(), "think": self.r.choice((0, 0, .1, .5, .5, .5, .7))})  # most people look before they press
        self.end()

    def play(self, steps, rule=None):
        """The same steps again. True if it breaks the same rule."""
        self.begin(); hit, self.missed = False, []
        for s in steps:
            if any(rule in (None, r) for r, _ in self.step(s)): hit = True; break
        n = len(self.steps); self.end()
        return n if hit else 0

    def shrink(self, steps, rule, most=80):
        tries = 0
        for tail in (1, 3, 8, 20, 60):  # most failures need only the last few steps
            if tail < len(steps):
                tries += 1
                if self.play(steps[-tail:], rule): steps = steps[-tail:]; break
        size = max(1, len(steps) // 2)
        while size and tries < most:
            i = 0
            while i < len(steps) and tries < most:
                less = steps[:i] + steps[i + size:]; tries += 1
                if less and (n := self.play(less, rule)): steps = less[:n]
                else: i += size
            size //= 2
        return steps


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--seed", type=int, default=int(time.time()) % 100000); ap.add_argument("--steps", type=int, default=400); ap.add_argument("--port", type=int, default=8360)
    ap.add_argument("--on", choices=("folder", "sample", "run", "volume"), default="folder", help="an open folder, the sample page with its tour, a run in progress, or volumes (needs --base)")
    ap.add_argument("--base", type=pathlib.Path, help="a folder of images and masks to copy, in place of the sample images. With its results, if it has been judged")
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path(tempfile.gettempdir()) / "monkey-found"); ap.add_argument("--replay", type=pathlib.Path); ap.add_argument("--shrink", action="store_true")
    a = ap.parse_args()
    saved = json.loads(a.replay.read_text()) if a.replay else None
    m = Monkey(saved["seed"] if saved else a.seed, saved["on"] if saved else a.on, a.port, a.base, a.out)
    began = time.time()
    try:
        if saved:
            rule = saved["rule"]
            if a.shrink:
                less = m.shrink(saved["steps"], rule); saved["steps"] = less; a.replay.write_text(json.dumps(saved, ensure_ascii=False, indent=0))
                print(f"{len(less)} steps are enough:", *map(json.dumps, less), sep="\n  ")
            else:
                print("STILL BREAKS" if m.play(saved["steps"], rule) else "does not break any more", "-", rule)
                if m.missed: print("  But these were not there to press, so it may prove nothing:", *m.missed, sep="\n    ")
            return 0
        print(f"seed {a.seed}, {a.steps} steps, {a.on}", flush=True); m.walk(a.steps)
        print(f"{a.steps} steps in {time.time() - began:.0f} s, in which the monkey saved {', '.join(f'{n} x {k}' for k, n in m.did.items()) or 'NOTHING'}. " + (f"{len(m.found)} rules broken:" if m.found else "Every rule held."))
        for rule, (n, more, at, f) in m.found.items(): print(f"  {n:4} x {rule} (first at step {at}, {m.out / f})")
        return 1 if m.found else 0
    finally:
        m.end(); m.b.run("close"); shutil.rmtree(m.ready or "", ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
