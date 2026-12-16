"""Walks through the whole test without a browser, with a stop in the middle, and looks at what is written: uv run workspaces/yoel/people-test/check.py
In place of a person there is this script. Its result is deleted at the end. On Windows and Mac."""
import json, pathlib, re, shutil, signal, subprocess, sys, time, urllib.request

HERE, NAME = pathlib.Path(__file__).resolve().parent, "a test person"
kept = {f.name for f in (HERE / "results").glob("*")}


def start():
    more = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if sys.platform == "win32" else {}
    p = subprocess.Popen(["uv", "run", "-q", str(HERE / "run.py"), "--no-browser"], stdout=subprocess.PIPE, text=True, encoding="utf-8", **more)
    return p, re.search(r"http\S+", p.stdout.readline())[0]


def ask(path, body=None, raw=False):
    r = urllib.request.urlopen(urllib.request.Request(at + path, None if body is None else json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=30).read()
    return r if raw else json.loads(r)


p, at = start(); pages = ask("", raw=True).decode(); assert "people.js" in pages and ask("people.js", raw=True) == (HERE / "people.js").read_bytes()
assert "error" in ask("people", {"name": " "}); now = ask("people", {"name": NAME}); file = pathlib.Path(now["file"]); assert file.name not in kept and NAME not in file.read_text(encoding="utf-8"), "only a letter"
asked = []
while now["at"] != "done":
    ask("people", {"part": now["at"]}); state = ask(f"api/state?since=0&boot="); cases = {c["id"]: c for c in state["cases"]}; c = cases[now["q"]]; shown = [c, *(cases[x] for x in now["others"])]
    for x in shown:  # what the page gets: the pictures, and nothing that the judge thinks
        assert ask(f"results/cases/{x['file']}.webp", raw=True)[8:12] == b"WEBP" and ask(f"results/cases/{x['file']}.masks.gz", raw=True) and not x["why"] and all(not m["reasons"] and m["quality"] is None for m in x["masks"])
    if now["at"] == "series":
        ask("api/say", {"lines": [{"kind": "decision", "case": c["id"], "files": c["files"], "judge": c["judge"], "outcome": "accept", "mask": 1}]}); s = ask("api/state")["run"]["series"]
        for _ in range(50):
            if s and s["case"] == c["id"] and len(s["like"]) == len(now["others"]): break
            time.sleep(.1); s = ask("api/state")["run"]["series"]
        assert s["case"] == c["id"] and set(s["like"]) == set(now["others"]), (s, now)
    asked.append(now["q"]); before = now["q"]; now = ask("people", {"q": now["q"], "what": {"says": "mask", "seconds": 1} if now["at"] == "ab" else {"unticked": now["others"][:1], "seconds": 1}})
    assert ask("people", {"q": before, "what": {"says": "others"}})["q"] == now["q"], "not twice"
    if len(asked) == 9:
        p.send_signal(signal.CTRL_BREAK_EVENT if sys.platform == "win32" else signal.SIGINT); p.wait(30); p, at = start(); assert ask("people")["at"] is None; now = ask("people", {"name": f" {NAME.upper()} "}); assert now["q"] not in asked, "it goes on where it was"
assert p.wait(30) == 0 and "Done, thank you" in p.stdout.read(); d = json.loads(file.read_text(encoding="utf-8")); assert d["done"] and len(d["answers"]) == len(set(asked)) == 33 and not file.with_suffix(".new").exists()
file.unlink(); kept or shutil.rmtree(HERE / "results"); print("ok", len(asked), "questions on", sys.platform, "app", d["app"])
