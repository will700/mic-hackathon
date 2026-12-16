"""Walks through every screen of the app and writes down each text that can be seen: python3 workspaces/yoel/words/capture.py WORKFOLDER OUT.json

WORKFOLDER holds made-up folders (folders.py makes them). It starts the tool on ports 8391 to 8393, at 127.0.0.1 only, and uses agent-browser.
States that cannot be reached by hand here (a lab's trouble, an agent that waits) are put on the page with made-up news of the tool."""
import json, os, pathlib, subprocess, sys, time

REPO, WORK, OUT = pathlib.Path(__file__).resolve().parents[3], pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2])
ENV = {**os.environ, "XDG_CONFIG_HOME": str(WORK / "config")}  # not the settings of whoever runs this
SEEN = """(() => {  // a list counts with its first three rows. What only a screen reader hears does not count
  const extra = [...document.querySelectorAll('#list li:nth-child(n+4), .folders button:nth-child(n+4), .spots .pin:nth-child(n+4)'), ...[...document.querySelectorAll('body *')].filter((x) => x.offsetWidth === 1 && getComputedStyle(x).position === 'absolute'), ...document.querySelectorAll('select')], was = extra.map((x) => x.style.display);
  extra.forEach((x) => (x.style.display = 'none'));
  const open = document.querySelector('dialog[open]'), tip = document.querySelector('#tour .tip'), fields = [...document.querySelectorAll('input[placeholder]')].filter((x) => x.getClientRects().length).map((x) => x.placeholder).concat([...document.querySelectorAll('select')].filter((x) => x.getClientRects().length).map((x) => x.selectedOptions[0].text));
  const text = (open || document.body).innerText; extra.forEach((x, i) => (x.style.display = was[i]));
  return JSON.stringify([...text.split('\\n'), ...fields].map((x) => x.replace(/\\s+/g, ' ').trim()).filter((x) => /[A-Za-z]/.test(x))); })()"""
screens, running = {}, []


def browser(*a, text=None):
    p = subprocess.run(["agent-browser", *map(str, a)], input=text, capture_output=True, text=True, timeout=60)
    if p.returncode:
        raise SystemExit(f"{a}: {p.stdout}{p.stderr}\n{(text or '')[:300]}")
    return p.stdout.strip()


def js(code, pause=.5):
    said = browser("eval", "--stdin", text=code); time.sleep(pause)
    return json.loads(said) if said and said != "undefined" else None


def shot(name):
    screens[name] = json.loads(js(SEEN, 0)); OUT.write_text(json.dumps(screens, indent=1, ensure_ascii=False))
    if os.environ.get("PICTURES"): browser("screenshot", pathlib.Path(os.environ["PICTURES"]).resolve() / f"{len(screens):02} {name.replace('/', ' ')}.png")
    print(f"{sum(len([w for w in line.split() if any(c.isalpha() for c in w)]) for line in screens[name]):4} {name}", flush=True)


def until(code, what="", most=60):
    end = time.time() + most
    while not js(f"!!({code})", .2):
        if time.time() > end:
            raise SystemExit(f"waited for {code} {what}\n" + "\n".join(json.loads(js(SEEN, 0))))


def tool(*a, port):
    p = subprocess.Popen(["uv", "run", "-q", REPO / "shared/app/run.py", *map(str, a), "--port", str(port), "--no-browser"], env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    running.append(p)
    for line in p.stdout:
        if "Ctrl-C" in line:
            return f"http://127.0.0.1:{port}/"
    raise SystemExit("the tool did not start")


def go(address, pause=1.2):
    browser("open", "about:blank"); browser("open", address); time.sleep(pause)


click = lambda s, pause=.9: js(f"(() => {{ const b = [...document.querySelectorAll({json.dumps(s)})].find((x) => x.getClientRects().length); if (!b) throw 'nothing at ' + {json.dumps(s)}; b.click(); }})()", pause)
slow = lambda s, pause=1.2: (time.sleep(.5), click(s, pause))  # an answer counts only after the screen has been there for a moment
case = lambda root, id, check="": (js(f"location.hash = '#/'", .4), js(f"location.hash = '#/case/{id}{check}'", 1.2))


def first_pages(at):
    go(at + "#/start"); shot("First page")
    go(at + "#/open"); shot("Open a folder")
    js("$('#folder').value = '/nothing/here'; look('/nothing/here')", 1); shot("Open a folder: wrong path")
    js(f"look({json.dumps(str(WORK / 'one'))})", 2); shot("Folder found: one mask each")
    js(f"look({json.dumps(str(WORK / 'lamella'))})", 2.5); shot("Folder found")
    click('[data-kind="lamella"]'); shot("Folder found: lamella chosen")
    js("document.querySelectorAll('details').forEach((x) => (x.open = true))"); shot("Folder found: both folds open")
    js(f"look({json.dumps(str(WORK / 'other'))})", 2.5); click('[data-kind="lamella"]'); shot("Folder found: other numbers")
    click('[data-kind="other"]'); shot("Folder found: another object")


def sample(at):
    go(at + "sample/"); until("RUN && RUN.status === 'finished'", most=120); time.sleep(1); js("sync.watched = false; queue()"); shot("Inbox")
    js("clearTimeout(sync.timer); poll = async () => {}")  # no news from here on, as the next ones are made up
    js("RUN = { ...RUN, status: 'running', done: 3, total: 20, current: ['img_0022'], quiet: 0, mine: true, seconds_left: 12 }; strip(); counts()", .1); shot("Inbox: judging")
    for status, more in (("running", "quiet: 80"), ("paused", "quiet: 0"), ("stopped", "quiet: 0"), ("failed", "error: 'The disk is full.'")):
        js(f"RUN = {{ ...RUN, status: '{status}', done: 3, total: 20, current: ['img_0022'], mine: true, {more} }}; strip()", .1); shot(f"Inbox: {'no progress' if 'quiet: 80' in more else status}")
    go(at + "sample/"); until("$('#list li')"); js("clearTimeout(sync.timer); poll = async () => {}; sync.watched = true; strip()", .1); shot("Inbox: just finished")
    js("$('.menu.modes').open = true", .3); shot("Inbox: menu of the modes")
    js("$('.menu.modes').open = false; $('#export').open = true", .3); shot("Inbox: Export")
    js("$('#export').open = false"); click('[data-tab="accept"]'); shot("Inbox: Accepted"); click('[data-tab="reject"]'); shot("Inbox: Sent back"); click('[data-tab="review"]')
    for name, code in (("the tool has stopped", "connection(false)"), ("an agent waits", "connection(true); RUN.wait = { left: null, stay: false, over: false }; waiting()"), ("an agent goes on in 9 seconds", "RUN.wait = { left: 9 }; waiting()"),
                       ("handed back", "RUN.wait = { over: true }; waiting()"), ("the lab does not answer", "RUN.wait = null; RUN.lab = { trouble: 'does not answer, as no program is listening there', to: 'https://lab.example', waiting: 2 }; queue()"),
                       ("notes of the tool", "RUN.lab = null; RUN.placeholder = true; RUN.notes = ['Left out, as they have no image: a, b.']; queue()")):
        js(code, .1); shot(f"Notice: {name}")
    # one image, as a person goes through it
    go(at + "sample/"); until("$('#list li')"); id = js("tourCase().id"); case(at, id); shot("Image: result, needs you")
    click("[data-look=mask]"); js("document.querySelectorAll('.panel details').forEach((x) => (x.open = true))"); shot("Image: what the tool checked")
    case(at, id, "/check"); shot("Question: A or B")
    js("answer([0], 'A')", 0) if False else slow('[data-ab="A"]'); shot("Question: after an answer")
    click('[data-say="name"]') if js("!!$('[data-say=\"name\"]')") else None; shot("Question: name the material")
    click('[data-say="pair"]'); click("#own"); shot("Draw"); click("#stop"); slow('[data-say="unsure"]') if js("!!$('[data-say=\"unsure\"]')") else None
    click("#now") if js("!!$('#now')") else None; shot("Image: result, some places open")
    js(f"""(async () => {{ const c = CASES['{id}'], m = c.order[0]; await tell(best(c).flags.map((f, i) => i).slice(0, first(c, best(c))).map((i) => ({{ kind: 'answer', ...about(c), mask: m + 1, place: i + 1, says: 'mask' }}))); render(); }})()""", 1.5); shot("Image: your answers fit")
    js(f"""(async () => {{ const c = CASES['{id}'], m = c.order[0]; await tell(best(c).flags.map((f, i) => i).slice(0, first(c, best(c))).map((i) => ({{ kind: 'answer', ...about(c), mask: m + 1, place: i + 1, says: 'others' }}))); render(); }})()""", 1.5); shot("Image: your answers changed the ranking")
    click(f"[data-mask=\"{js(f'CASES[{json.dumps(id)}].order[0]')}\"]"); shot("Image: with your corrections")
    slow('[data-do="corrected"]', 2); shot("Next image after a decision"); case(at, id); shot("Image: you accepted it"); js("$('#reopen').click()", 1.2); slow('[data-do="image again"]', 1.5); case(at, id); shot("Image: you sent it back")
    js("$('#reopen').click()", 1.2)
    calm = js("(inRoute('review').find((c) => !first(c, best(c)) && best(c).flags.length) || {}).id")
    if calm:
        case(at, calm); shot("Image: no clear mistake"); click("#again"); shot("Question: what is inside the outline")
    case(at, js("inRoute('accept')[0].id")); shot("Image: the tool accepted it"); case(at, js("inRoute('reject')[0].id")); shot("Image: the tool sent it back")
    js("location.hash = '#/models'", 2.5); shot("Where your models go wrong")


def series(at):
    go(at + 'sample/'); until("RUN && RUN.status === 'finished' && $('#list li')", most=120); time.sleep(2)
    # the sample has no scene with several images that wait, so the tool's news is made up
    js("""(async () => { const c = inRoute('review')[0]; await tell([decisionLine(c, { outcome: 'accept', mask: c.order[0] })]); clearTimeout(sync.timer); note = null;
      RUN.series = { case: c.id, like: inRoute('review').slice(0, 4).map((x) => x.id) }; location.hash = seriesLink(c.id); })()""", 3)
    until("$('#take') && !$('#take').disabled"); shot("Images that look the same"); js("$('.enlarge').click()", .8); shot("Images that look the same: one large"); js("$('#large').close(); location.hash = '#/'", .8)
    shot("Inbox: others look the same"); js("location.reload()", 3)
    js("(async () => { for (const c of inRoute('review')) await tell([decisionLine(c, c.masks.length ? { outcome: 'accept', mask: c.order[0] } : { outcome: 'reject', next: 'image again' })]); tab = 'review'; note = null; queue(); })()", 3); shot("Inbox: you are done")


def tour(at):
    go(at + "sample/"); js("note = null; (async () => { for (const c of ALL.filter((c) => said(c).outcome)) await tell([decisionLine(c, {})]); })()", 3)
    js("ALL.forEach((c) => { c.said = {}; }); tourStart()", 1)
    tip = lambda k: screens.update({f"Tour: step {k}": json.loads(js("JSON.stringify($('#tour .tip').innerText.split('\\n').map((x) => x.trim()).filter((x) => /[A-Za-z]/.test(x)))", 0))}) or print("    tour", k, screens[f"Tour: step {k}"], flush=True)
    for k, s in enumerate(js("TOUR.map((s) => [s.on || '', s.text])", 0), 1):
        if k == 1: tip(1)
    js("tour.i = 1", .6); tip(2); click("#head .main", 1.5); tip(3)
    js("(async () => { const c = CASES[tour.id]; await tell(best(c).flags.slice(0, first(c, best(c))).map((f, i) => ({ kind: 'answer', ...about(c), mask: c.order[0] + 1, place: i + 1, says: 'mask' }))); render(); })()", 2); tip(4)
    js("tour.i = 4; location.hash = '#/'", 1.5); tip(5); js("tour.on = false; $('#tour').remove(); $('#app').inert = false", .3)
    OUT.write_text(json.dumps(screens, indent=1, ensure_ascii=False))


def others(at):
    for folder, object, name in (("one", "lamella", "One mask"), ("deep", "vesicle", "Volume"), ("other", "other", "Another object")):
        what = {"object": object + (":Nucleus" if object == "other" else ""), "numbers": {"0": "Background", "10": "Membrane", "20": "Nucleus"} if object == "other" else {}}
        go(at + "#/start"); js(f"ask('open', {json.dumps({'folder': str(WORK / folder), **what, 'results': str(WORK / 'results' / folder)})}).then((x) => {{ window.said = x; location.hash = '#/'; poll(); }})", 2)
        until("RUN && RUN.status === 'finished'", str(js("window.said", 0)), 120); js("sync.watched = false; queue()"); shot(f"{name}: inbox")
        for k, id in enumerate(js("ALL.filter((c) => c.status === 'done').map((c) => c.id)")[:2]):
            case(at, id); shot(f"{name}: image {k + 1}")
        if js("!!$('#again')"):
            click("#again"); shot(f"{name}: question")
        if folder == "one":
            case(at, "broken"); shot("An image that could not be read"); go(at + "#/start"); shot("First page: with a folder open")
            js("location.hash = '#/models'", 1.5); shot("Where your models go wrong: nothing to say")


def lab(at):
    go(at + "#/connect", 2); shot("Connect your lab: first page")
    js("ask('connect', { folder: %s, object: 'lamella', numbers: {} }).then(poll)" % json.dumps(str(WORK / "lab")), 2.5); go(at + "#/connect", 2.5); shot("Connect your lab: on this computer")
    js("document.querySelectorAll('.connect details').forEach((x) => (x.open = true))"); shot("Connect your lab: fold open")
    click('[data-place="network"]'); shot("Connect your lab: our network"); click('[data-place="else"]'); shot("Connect your lab: somewhere else")
    out = "{ start: 'mk_ab12', port: 8400, where: '%s', name: 'http://lab-computer:8400', address: '', knocks: [{ what: 'image', from: '10.0.0.7', times: 3, first: Date.now(), last: Date.now() }, { what: 'refused', from: '10.0.0.9', why: 'it sent a wrong key', last: Date.now() }] }"
    for place in ("network", "else"):  # made-up news, as nothing is opened to the network here
        js(f"clearTimeout(lab.timer); lab.place = '{place}'; lab.get = ''; lab.key = 'mk_ab12cd34'; lab.says = {{ ...lab.says, outside: {out % place} }}; labOn(lab.says); labLive(lab.says); clearTimeout(lab.timer)", .4); shot(f"Connect your lab: {'our network' if place == 'network' else 'somewhere else'}, with a key")
    go(at + "#/connect", 2); click('[data-get="call"]'); js("$('#lab-to').value = 'http://127.0.0.1:8393/decisions'; $('#lab-save button').click()", 2); shot("Connect your lab: address saved")
    js("$('#lab-test').click()", 2); shot("Connect your lab: test failed"); js("$('#lab-change').click()", 1); shot("Connect your lab: change the address"); js("$('#lab-keep').click()", 1)
    js("$('#lab-move').click()", 1); click('[data-kind="vesicle"]'); shot("Connect your lab: change or disconnect"); js("ask('leave', {})", 1)


if __name__ == "__main__":
    try:
        browser("set", "viewport", 1280, 800); at = tool("demo", port=8391)
        parts = {"first": first_pages, "sample": sample, "series": series, "tour": tour, "others": others, "lab": lab}
        if OUT.exists(): screens.update(json.loads(OUT.read_text()))
        for k in sys.argv[3:] or parts: parts[k](at)
    finally:
        [p.terminate() for p in running]; browser("close")
