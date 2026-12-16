"""Takes the four pictures of the docs again, after the page changed: python3 workspaces/yoel/words/docs_pictures.py WORKFOLDER
WORKFOLDER/same holds six lamella images of one scene (img_0004, 0148, 0093, 0091, 0082, 0025, all of them dev images)."""
import pathlib, subprocess, sys
WORKS = sys.argv[1]; sys.argv[2:] = [str(pathlib.Path(WORKS) / "x.json")]
from capture import *
DOCS = REPO / "shared/app/mask_inbox/docs"

def snap(name, size):
    js("document.activeElement?.blur(); 0", .4); png = WORK / f"{name}.png"; browser("screenshot", png)
    subprocess.run(["uv", "run", "-q", "--with", "pillow", "python", "-c", f"from PIL import Image; Image.open({str(png)!r}).convert('RGB').resize({size}, Image.LANCZOS).save({str(DOCS / (name + '.webp'))!r}, quality=82, method=6)"], check=True); print(name, flush=True)
try:
    browser("set", "viewport", 1280, 800, 2); at = tool("demo", port=8391)
    go(at + "sample/"); until("RUN && RUN.status === 'finished' && $('#list li')", most=120); time.sleep(1); js("sync.watched = false; queue()", 1.2); snap("inbox", (1440, 900))
    id = js("tourCase().id"); case(at, id, "/check"); snap("question", (1440, 900)); case(at, id); snap("result", (1440, 900))
    go(at + "#/start"); js(f"ask('open', {json.dumps({'folder': str(WORK / 'same'), 'object': 'lamella', 'numbers': {}, 'results': str(WORK / 'same-results')})}).then(() => {{ location.hash = '#/'; poll(); }})", 2)
    until("RUN && RUN.status === 'finished'", most=100)
    # the tool accepts these by itself and would not ask about them, so what it offers is made up here
    js("(async () => { const c = CASES.img_0004; await tell([decisionLine(c, { outcome: 'accept', mask: c.order[0] })]); await poll(); clearTimeout(sync.timer); poll = async () => {}; RUN.series = { case: c.id, like: ALL.filter((x) => x !== c).map((x) => x.id) }; location.hash = seriesLink(c.id); })()", 3); until("$('#take') && !$('#take').disabled"); snap("same", (1280, 800))
finally:
    [p.terminate() for p in running]; browser("set", "viewport", 1280, 800, 1); browser("close")
