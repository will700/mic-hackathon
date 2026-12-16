"""Pictures of six screens, 1440 x 900: python3 workspaces/yoel/words/shots.py WORKFOLDER OUT (a folder for the pictures). Two such folders side by side: sheet.py"""
import pathlib, sys
out = pathlib.Path(sys.argv[2]).resolve(); out.mkdir(parents=True, exist_ok=True); sys.argv[2] = str(out / "x.json")
from capture import *

def snap(name): js("note = null; 0", .3); browser("screenshot", out / f"{name}.png"); print(name, flush=True)
try:
    browser("set", "viewport", 1440, 900); at = tool("demo", port=8391)
    go(at + "#/start"); snap("1 first page")
    go(at + "#/open"); js(f"look({json.dumps(str(WORK / 'other'))})", 2.5); click('[data-kind="other"]'); snap("2 opening a folder")
    go(at + "sample/"); until("RUN && RUN.status === 'finished' && $('#list li')", most=120); time.sleep(1); js("sync.watched = false; queue()", 1); snap("3 inbox")
    id = js("tourCase().id"); case(at, id, "/check"); snap("4 question")
    case(at, id); js(f"""(async () => {{ const c = CASES['{id}'], m = c.order[0]; await tell(best(c).flags.map((f, i) => i).slice(0, first(c, best(c))).map((i) => ({{ kind: 'answer', ...about(c), mask: m + 1, place: i + 1, says: 'others' }}))); render(); }})()""", 1.5)
    js(f"""(async () => {{ const c = CASES['{id}']; await tell(Object.keys(said(c).flags).map((k) => ({{ kind: 'answer', ...about(c), mask: +k.split(':')[0] + 1, place: +k.split(':')[1] + 1, says: null }}))); render(); }})()""", 1.5); snap("5 result")
    js("(async () => { for (const c of inRoute('review')) await tell([decisionLine(c, { outcome: 'accept', mask: c.order[0] })]); tab = 'review'; note = null; location.hash = '#/'; queue(); })()", 3); snap("6 done")
finally:
    [p.terminate() for p in running]; browser("close")
