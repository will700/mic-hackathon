# Tries to get a wrong or an old mask into results/approved. After every action, without waiting, each file there must hold the pixels of
# the mask that is accepted at that moment. And when all is quiet, each accepted image has its file, or NOT-COMPLETE.txt says otherwise.
import random, collections, threading, signal
sys.path.insert(0, str(M.APP))
from mask_inbox import correct, readers
seed, steps = int(os.environ.get("SEED", 1)), int(os.environ.get("STEPS", 150)); rnd = random.Random(seed); did, bad = collections.Counter(), []
d, r = w / "data", w / "data/results"; A = r / "approved"
second = None
def other(body=None, what="state?since=0"):
    q = urllib.request.Request(f"http://127.0.0.1:8363/api/{what}", None if body is None else json.dumps(body).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=60) as f: return json.load(f)
    except urllib.error.HTTPError as e: return {"HTTP": e.code, **json.load(e)}
def window(on):
    global second
    if second: second.kill(); second.wait(); second = None
    if on:
        second = subprocess.Popen([sys.executable, str(M.APP / "run.py"), "--port", "8363", "--no-browser", "view", str(r)], stdout=open(t.log, "ab"), stderr=subprocess.STDOUT)
        for _ in range(200):
            try: other(); return
            except OSError: time.sleep(.05)
def check(after, quiet=False):
    there = {}
    for f in (sorted(A.iterdir()) if A.is_dir() else []):
        if f.suffix.lower() in (".tif", ".tiff") and f.name not in strange:
            try: there[f.name] = readers.digest(tifffile.imread(f))
            except FileNotFoundError: pass  # taken away while we looked
            except Exception as e: bad.append((after, f.name, f"not readable: {e!r}"))
    s = st(); mode = s["mode"]; want = {}
    for c in s["cases"]:
        x = c["said"]; m = x.get("mask") if x.get("outcome") == "accept" else c["order"][0] if not x.get("outcome") and c.get("order") and c["status"] == "done" and not x.get("held") and c["verdict"][mode] == "accept" else None
        if c["status"] in ("done", "failed") and m is not None:
            fixed = x.get("corrected") if x.get("outcome") == "accept" else None
            want[c["id"]] = readers.digest(tifffile.imread(r / fixed["file"])) if fixed else readers.content(c["files"], c["masks"][m]["source"])
    for name, got in there.items():
        id = pathlib.Path(name).stem
        if id not in want: bad.append((after, name, "is in approved and not accepted"))
        elif want[id] != got: bad.append((after, name, "holds another mask than the accepted one"))
    if quiet:
        missing = set(want) - {pathlib.Path(n).stem for n in there}; mark = (A / "NOT-COMPLETE.txt").exists(); open_ = [c["id"] for c in s["cases"] if c["id"] not in want and c["said"].get("outcome") != "reject" and not (not c["said"].get("outcome") and not c["said"].get("held") and c.get("verdict", {}).get(mode) == "reject")]
        if missing and not mark: bad.append((after, missing, "are accepted, have no file, and nothing says so"))
        if open_ and not mark: bad.append((after, open_, "wait for a person, and the folder looks complete"))
        if missing and not s["run"].get("warning"): did["quiet, but still missing"] += 1
    return want
def say(id, outcome, mask=None, step="", on=ask):
    c = next(x for x in (st() if on is ask else other())["cases"] if x["id"] == id); line = {"kind": "decision", **about(c), "outcome": outcome, "mask": mask, "next_step": step, "saw": c["said"].get("outcome")}
    return on("say", {"lines": [line]}) if on is ask else other({"lines": [line]}, "say")
strange = set(); print("seed", seed, open_(), wait()); time.sleep(1); ids = [c["id"] for c in st()["cases"] if c["status"] == "done" and len(c["masks"]) == 3]; check("start")
masks = {m: {p.name: p.read_bytes() for p in (d / "masks" / m).iterdir()} for m in ("model_1", "model_2", "model_3")}
ops = {"accept": 8, "corrected": 8, "reject": 5, "undo": 5, "mode": 3, "other window": 3, "both at once": 3, "answer": 3, "swap a mask": 2, "put it back": 2, "open again": 2, "kill": 1.5, "write into approved": 2, "delete in approved": 1, "second window": 1, "swap during accept": 2, "wait": 3}
for n in range(steps):
    op = rnd.choices(list(ops), ops.values())[0]; id = rnd.choice(ids); did[op] += 1; x = None
    c = case(id)
    if not c: continue
    if op == "accept": x = say(id, "accept", rnd.randint(1, 3))
    elif op == "corrected":  # answer that another material is there, then accept the mask with that filled in
        say(id, None); j = c["order"][0]; f = c["masks"][j]["flags"]
        if f:
            p = rnd.randrange(min(3, len(f))); ask("say", {"lines": [{"kind": "answer", **about(c), "mask": j + 1, "place": p + 1, "says": rnd.choice([k for k in range(5) if k != f[p]["says"]])}]})
            c = case(id); j = rnd.randrange(3); todo, key = correct.fixes(c, c["said"], j)
            if todo: x = ask("say", {"lines": [{"kind": "decision", **about(c), "outcome": "accept", "mask": j + 1, "next_step": "", "corrected": key}]}); did["corrected, accepted"] += "ok" in x
    elif op == "reject": x = say(id, "reject", None, rnd.choice(("image again", "segment again")))
    elif op == "undo": x = say(id, None)
    elif op == "mode": x = ask("say", {"lines": [{"kind": "mode", "mode": rnd.choice(("cautious", "balanced", "lenient"))}]})
    elif op == "other window" and second: x = say(id, *rnd.choice((("accept", rnd.randint(1, 3)), ("reject", None, "image again"), (None,))), on=other)
    elif op == "both at once" and second:
        a, b = rnd.randint(1, 3), rnd.randint(1, 3); two = [threading.Thread(target=lambda: say(id, "accept", a)), threading.Thread(target=lambda: say(id, rnd.choice(("accept", "accept")), b, on=other))]; [q.start() for q in two]; [q.join() for q in two]
    elif op == "answer" and c["masks"][c["order"][0]]["flags"]: x = ask("say", {"lines": [{"kind": "answer", **about(c), "mask": c["order"][0] + 1, "place": 1, "says": rnd.choice((0, 1, 2, 3, "unsure", None))}]})
    elif op in ("swap a mask", "swap during accept"):
        m, y = rnd.choice(list(masks)), rnd.choice(ids); src = masks[m].get(f"{y}.tif") or next(iter(masks[m].values()))
        q = threading.Thread(target=lambda: say(id, "accept", int(m[-1]))) if op == "swap during accept" else None
        if q: q.start()
        (d / "masks" / m / f"{id}.tif").write_bytes(src)
        if q: q.join()
    elif op == "put it back": m = rnd.choice(list(masks)); (d / "masks" / m / f"{id}.tif").write_bytes(masks[m][f"{id}.tif"])
    elif op == "open again": x = open_(); check(op); wait()
    elif op == "kill":
        q = threading.Thread(target=lambda: say(id, "accept", rnd.randint(1, 3)));
        def safe():
            try: say(id, "accept", 2)
            except Exception: pass
        q = threading.Thread(target=safe); q.start(); time.sleep(rnd.choice((0, .01, .03, .08))); t.p.kill(); t.p.wait(); q.join(); t.start(); wait()
    elif op == "write into approved" and A.is_dir():
        f = A / f"{id}.tif"; f.write_bytes(next(iter(masks["model_1"].values()))); strange.add(f.name); x = say(id, "accept", rnd.randint(1, 3)); urllib.request.urlopen("http://127.0.0.1:8362/results/approved.zip", timeout=60).read(); strange.discard(f.name)  # ours: the tool looks for such files when the folder is opened or exported
    elif op == "delete in approved" and A.is_dir(): [f.unlink(missing_ok=True) for f in list(A.glob("*.tif"))[:3]]
    elif op == "second window": window(not second)
    elif op == "wait": time.sleep(rnd.choice((.3, 1.2)))
    if x and "HTTP" in x: did[f"{op} refused"] += 1; why.add(x["error"][:110]) if "why" in globals() else globals().__setitem__("why", {x["error"][:110]})
    k = len(bad); check(op)
    for b in bad[k:]: print(f"  ! step {n}", *b)
for _ in range(40):  # until it is quiet
    time.sleep(.5); s = st()
    if s["run"]["approved"]["left"] == 0: break
k = len(bad); want = check("the end", quiet=True); [print("  ! end", *b) for b in bad[k:]]
print(f"seed {seed}: {sum(v for k, v in did.items() if k in ops)} actions, {len(bad)} wrong. At the end {len(list(A.glob('*.tif')))} files for {len(want)} accepted.", dict(did)); print("refused because:", globals().get("why")); print("warning:", s["run"]["warning"], s["run"]["approved"]); print("not-approved holds", len(list((r / "not-approved").glob("*"))) if (r / "not-approved").exists() else 0)
window(False)
