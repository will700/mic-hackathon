"""The results folder, and the run that fills it.

    results/
      run.json         which judge, how far it is, and one entry per case
      cases/           per case: the entry (.json, written last, so it means "judged"), the picture, a thumbnail, the packed masks
      answers.jsonl    what the person said. Lines are only ever added
      scores.csv       one row per mask
      decisions.csv    one row per case: the tool's verdict and the person's, who wins
      messages.jsonl   with --notify: what the lab was told (lab.py)
"""
import collections, contextlib, csv, datetime, io, itertools, json, multiprocessing, os, pathlib, threading, time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from concurrent.futures.process import BrokenProcessPool
from . import FORMAT, NAME, OBJECTS, Problem, judging, readers
from .judging import MODES, swap_in

NEXT = ("image again", "segment again")
SAYS = ("mask", "others", "else", "unsure")
OURS = ("run.json", "answers.jsonl", "messages.jsonl", "scores.csv", "decisions.csv")


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def add_lines(f, lines):
    """Add to a file of lines. Returns only once they are on disk."""
    text = "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lines).encode()
    with open(f, "ab+") as out:
        if out.tell():
            out.seek(-1, os.SEEK_END)
            if out.read(1) != b"\n":
                text = b"\n" + text
        out.write(text)
        out.flush()
        os.fsync(out.fileno())


def read_lines(f):
    out = []
    for raw in (f.read_bytes() if f.exists() else b"").decode("utf-8", "replace").split("\n"):
        try:
            line = json.loads(raw)
            line["kind"]
            out.append(line)
        except (ValueError, KeyError, TypeError):
            pass  # the end of a line that was being written when the power went
    return out


class Lock:
    """One run per results folder. The system lets go of it when the process ends, however it ends."""
    def __init__(self, path):
        self.path = path
        try:
            self.f = open(path, "a")
        except OSError as e:
            raise Problem(f"Results cannot be saved in {path.parent}: {e.strerror or e}.")
        try:
            import fcntl
            fcntl.flock(self.f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except ImportError:  # Windows
            import msvcrt
            try:
                msvcrt.locking(self.f.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                self.busy()
        except BlockingIOError:
            self.busy()
        except OSError:
            pass  # some network drives have no locks. Better to work without one than not at all

    def busy(self):
        self.f.close()
        raise Problem(f"Another run is working in {self.path.parent}. Stop that one first.")

    def close(self):
        self.f.close()


class Store:
    """What is in one results folder, in memory and on disk. Every change of a case gets a number, so the page can ask what is new."""
    def __init__(self, path, create=False):
        self.path, self.lock = pathlib.Path(path).expanduser().resolve(), threading.RLock()
        self.run, self.cases, self.revs, self.rev, self.lines, self.heard, self.seen, self.warning = {}, {}, {}, 0, [], 0, None, None
        self.moved, self.wrote = time.time(), 0
        try:
            if create:
                theirs = [n for n in OURS if (self.path / n).exists()]
                if theirs and not (self.path / "cases").is_dir():
                    raise Problem(f"{self.path} already holds a {theirs[0]} that this tool did not make. Choose another place for the results.")
                (self.path / "cases").mkdir(parents=True, exist_ok=True)
            elif not (self.path / "run.json").is_file():
                raise Problem(f"There are no results in {self.path}. Choose the folder that holds run.json.")
        except OSError as e:
            raise Problem(f"Results cannot be saved in {self.path}: {e.strerror or e}. Choose another place for them.")
        self.read()

    def put(self, entry):
        with self.lock:
            if self.cases.get(entry["id"]) != entry:
                self.rev += 1
                self.cases[entry["id"]], self.revs[entry["id"]] = entry, self.rev

    def read(self, deep=True):
        with self.lock:
            f = self.path / "run.json"
            try:
                stamp = f.stat().st_mtime_ns
                run = json.loads(f.read_text(encoding="utf-8"))
                for entry in run.pop("cases"):
                    self.put(entry)
                self.run, self.seen = run, stamp
            except FileNotFoundError:
                pass
            except (ValueError, KeyError, TypeError, AttributeError):
                if not deep:
                    return
                self.warning = "run.json was damaged, so it was made again from the cases."
            if deep:  # run.json can be a moment behind when the tool was killed. The case files are never behind
                for f in sorted((self.path / "cases").glob("*.json")):
                    try:
                        entry = json.loads(f.read_text(encoding="utf-8"))
                        new, old = self.run.get("judge", {}).get("version"), self.cases.get(entry["id"], {}).get("files")
                        if f.stem == entry["file"] == judging.file_name(entry["id"]) and entry["judge"] == (new or entry["judge"]) and entry["files"] == (old or entry["files"]):
                            self.put(entry)  # not if it is left from before the judge or the files changed
                    except (ValueError, KeyError, TypeError):
                        pass  # it counts as not judged
            self.listen()

    def refresh(self):
        """Pick up what another process did: a run without a page, or a second page."""
        with self.lock:
            try:
                if (self.path / "run.json").stat().st_mtime_ns != self.seen:
                    self.read(deep=False)
            except OSError:
                pass
            self.listen()

    # What the person said
    def listen(self):
        f = self.path / "answers.jsonl"
        size = f.stat().st_size if f.exists() else self.heard
        if size == self.heard:
            return
        self.heard, self.lines = size, read_lines(f)
        for id in {line.get("case") for line in self.lines} & set(self.cases):
            self.rev += 1
            self.revs[id] = self.rev

    def mode(self):
        return next((line["mode"] for line in reversed(self.lines) if line["kind"] == "mode" and line.get("mode") in MODES), "balanced")

    def said(self):
        """For each case: what the person said that still holds. An answer is about one place of one judge, so it holds while the files
        and the judge are the same. A decision is about the files, so it also holds when the judge changes. When the files changed
        after a decision, it becomes "earlier" and the case goes back to the person, unless the change is what they asked for.
        "wrong": they found a mistake in the mask the tool ranks first. That stays true with other masks around it, or another judge."""
        out, before, wrong = {}, {}, {}
        for line in self.lines:
            c = self.cases.get(line.get("case"))
            if not c or line["kind"] == "mode" or not c.get("files"):
                continue
            s, same = out.setdefault(c["id"], {"flags": {}}), line.get("files") == c["files"]
            m = self.which(c, line)
            if line["kind"] == "decision":
                holds = same and (line.get("outcome") != "accept" or m is not None)
                what = {"outcome": line["outcome"], "next": line.get("next_step") or "", **({"mask": m if holds else line["mask"] - 1} if line.get("mask") else {})} if line.get("outcome") else {}
                if holds:
                    for k in ("outcome", "mask", "next"):
                        s.pop(k, None)
                    s.update(what)
                else:
                    before[c["id"]] = {} if self.as_asked(line, c) else what
                s.pop("earlier", None)
                if not s.get("outcome") and before.get(c["id"]):  # also after an undo: the case then waits for them again, and is not the tool's
                    s["earlier"] = before[c["id"]]
                continue
            wrong.setdefault(c["id"], {})[line.get("files"), line.get("judge"), line.get("source"), line.get("place")] = line.get("says") in ("others", "else")
            if same and m is not None and line.get("judge") == c.get("judge"):
                key = f"{m}:{line['place'] - 1}"
                s["flags"].pop(key, None)
                if line.get("says"):
                    s["flags"][key] = line["says"]
        for id, found in wrong.items():
            c = self.cases[id]
            if c.get("order"):
                first = readers.parts(c["files"])[0], readers.content(c["files"], c["masks"][c["order"][0]]["source"])
                if any(yes and (readers.parts(files)[0], readers.content(files, source)) == first for (files, _, source, _), yes in found.items()):
                    out[id]["wrong"] = True
        return out

    @staticmethod
    def which(c, line):
        """The mask a line is about. By the name of its source, as the numbers shift when a mask cannot be read for once."""
        if not line.get("mask") or "masks" not in c:
            return line["mask"] - 1 if line.get("mask") else None
        return next((i for i, m in enumerate(c["masks"]) if m["source"] == line.get("source")), None)

    @staticmethod
    def as_asked(line, c):
        """The person asked for a new image, or new masks, and here they are. So the tool may judge the case as a new one. But never
        may it accept a mask they turned down: that other masks came is not enough, the best one must be new."""
        (was, old), (image, masks) = readers.parts(line.get("files")), readers.parts(c["files"])
        if line.get("next_step") == "image again":
            return image != was and not c.get("stale")
        if line.get("next_step") != "segment again":
            return False
        return (readers.content(c["files"], c["masks"][c["order"][0]]["source"]) if c.get("order") else None) not in old.values() and masks != old

    @staticmethod
    def doubted(c, said):
        """The person found a mistake in the mask the tool ranks first. If the tool accepted it, it needs the person again."""
        return bool(said.get("wrong"))

    def say(self, lines):
        """Check what the page sends and write it down. Returns only once it is on disk."""
        with self.lock:
            done = []
            for line in lines:
                kind = line.get("kind")
                if kind == "mode":
                    if line.get("mode") not in MODES:
                        raise Problem("There is no such mode.")
                    done.append({"time": now(), "kind": "mode", "mode": line["mode"]})
                    continue
                c = self.cases.get(line.get("case"))
                if not c or c["status"] not in ("done", "failed") or line.get("files") != c["files"] or line.get("judge") != c["judge"]:
                    raise Problem("This case has changed since you opened it. Look at it again before you decide.")
                if kind == "decision" and "saw" in line and line["saw"] != self.said().get(c["id"], {}).get("outcome"):
                    raise Problem("This case was decided in another window a moment ago. Look at it again.")
                new = {"time": now(), "kind": kind, "case": c["id"]}
                m = line.get("mask")
                if m is not None and not (type(m) is int and 1 <= m <= len(c["masks"])):
                    raise Problem("There is no such mask.")
                if kind == "decision":
                    outcome, step = line.get("outcome"), line.get("next_step")
                    if outcome not in ("accept", "reject", None) or (outcome == "accept") != (m is not None) or (outcome == "reject") != (step in NEXT):
                        raise Problem("That is not a decision.")
                    new.update(outcome=outcome, mask=m, source=m and c["masks"][m - 1]["source"], next_step=step if outcome == "reject" else "")
                elif kind == "answer":
                    p, says = line.get("place"), line.get("says")
                    if m is None or type(p) is not int or not 1 <= p <= len(c["masks"][m - 1]["flags"]) or says not in (*SAYS, None):
                        raise Problem("That is not an answer.")
                    new.update(mask=m, source=c["masks"][m - 1]["source"], place=p, **self.in_words(c, m - 1, p - 1, says), says=says)
                else:
                    raise Problem("That is neither an answer nor a decision.")
                done.append({**new, "files": c["files"], "judge": c["judge"], "placeholder_scores": c["placeholder_scores"]})
            add_lines(self.path / "answers.jsonl", done)
            self.listen()
            self.tables(scores=False)

    @staticmethod
    def in_words(c, m, p, says):
        """The same answer for someone who reads the file: which slice and pixels of the original, and which class."""
        f, names, (step, deep) = c["masks"][m]["flags"][p], c["classes"], c["step"]
        here, there = names[f["says"]], None if f["others"] is None else names[f["others"]]
        return {"slice": f["z"] * deep + 1, "box": [min(v * step, c["raw"][i % 2]) for i, v in enumerate(f["box"])], "mask_says": here, "others_say": there or "",
                "person_says": {"mask": here, "others": there or f"not {here}", "else": "something else", "unsure": "not sure"}.get(says)}

    # Files for people and other programs
    def judged(self):
        return [c for c in self.cases.values() if c["status"] in ("done", "failed")]

    def decision(self, c, said, mode):
        tool = c.get("verdict", {}).get(mode, "")  # none yet: it is waiting to be judged again
        if said.get("outcome"):
            return said["outcome"], "person", "" if said.get("mask") is None else said["mask"] + 1, said.get("next", ""), tool
        if "earlier" in said or tool == "accept" and self.doubted(c, said):
            return "review", "", "", "", tool
        return tool, "" if tool == "review" else "tool", c["order"][0] + 1 if tool == "accept" else "", "", tool

    def count(self):
        """How many cases went where, and how many of those that wait for a person had a file or a judge that failed."""
        said, mode = self.said(), self.mode()
        went = [(self.decision(c, said.get(c["id"], {}), mode)[0], c) for c in self.judged()]
        n = collections.Counter(k for k, _ in went)
        return {**{k: n[k] for k in ("accept", "review", "reject")}, "broken": sum(k == "review" and (c["status"] == "failed" or "problem" in c) for k, c in went)}

    def table(self, name):
        said, mode, pc = self.said(), self.mode(), lambda x: "" if x is None else round(100 * x, 1)
        if name == "decisions":
            rows = [["case", "outcome", "decided_by", "mask", "next_step", "tool_said", "mode", "placeholder_scores", "source"]]
            listed = [c for c in self.cases.values() if c["status"] in ("done", "failed") or said.get(c["id"], {}).get("outcome")]
            for c in listed:
                what = self.decision(c, said.get(c["id"], {}), mode)
                source = c["masks"][what[2] - 1]["source"] if what[2] and c.get("masks") else ""  # none while the case is being judged again
                rows.append([c["id"], *what, mode, c.get("placeholder_scores", self.run.get("placeholder_scores", True)), source])
        elif name == "scores":
            # One column for each reason the judge gave, whatever they are called, after the columns that are always there
            keys = list(dict.fromkeys(r["key"] for c in self.judged() for m in c["masks"] for r in m["reasons"]))
            rows = [["case", "rank", "mask", "source", "score", "comparable_between_cases", "places_to_check", "placeholder_scores", *keys]]
            for c in self.judged():
                for rank, i in enumerate(c["order"], 1):
                    m = c["masks"][i]
                    rows.append([c["id"], rank, i + 1, m["source"], pc(m["rank_score"] if m["quality"] is None else m["quality"]), m["quality"] is not None,
                                 len(m["flags"]), c["placeholder_scores"], *(pc({r["key"]: r["score"] for r in m["reasons"]}.get(k)) for k in keys)])
        else:
            rows = [["case", "mask", "place", "slice", "box_x0_y0_x1_y1", "mask_says", "others_say", "person_says", "placeholder_scores"]]
            for id, s in said.items():
                for key, says in s["flags"].items():
                    (m, p), c = map(int, key.split(":")), self.cases[id]
                    w = self.in_words(c, m, p, says)
                    rows.append([id, m + 1, p + 1, w["slice"], " ".join(map(str, w["box"])), w["mask_says"], w["others_say"], w["person_says"], c["placeholder_scores"]])
        buf = io.StringIO()
        # A cell that starts like a formula would run in a spreadsheet, and file names come from anywhere
        csv.writer(buf, lineterminator="\n").writerows([f"'{v}" if isinstance(v, str) and v[:1] in ("=", "+", "-", "@") else v for v in row] for row in rows)
        return buf.getvalue()

    def tables(self, scores=True):
        with self.lock:
            self.listen()  # the person may be deciding in another process, on the page
            for name in ("decisions", "scores")[:2 if scores else 1]:
                try:
                    swap_in(self.path / f"{name}.csv", self.table(name).encode())
                    self.warning = None
                except PermissionError:  # on Windows a spreadsheet has it open. It is made from the other files, so nothing is lost
                    self.warning = f"{name}.csv could not be updated. " + ("It is open in another program. Close it there." if os.name == "nt" else f"This account may not write in {self.path}.")

    def write(self, force=True):
        """run.json and the two tables. They hold every case, so during a run they are written once a second at most."""
        with self.lock:
            if not force and time.time() - self.wrote < 1:
                return
            self.wrote, self.run["updated"] = time.time(), now()
            swap_in(self.path / "run.json", json.dumps({**self.run, "cases": list(self.cases.values())}, separators=(",", ":"), ensure_ascii=False).encode())
            self.seen = (self.path / "run.json").stat().st_mtime_ns
            self.tables()


class Runner:
    """Judges what is not judged yet, a few cases at a time, in processes of their own. With a door (lab.py), cases also come in by web call."""
    def __init__(self, store, folder, object, spec="placeholder", workers=None, watch=False, on_case=None, door=None):
        if object not in OBJECTS:
            raise Problem(f"There is no kind of object called {object}. Choose one of {', '.join(OBJECTS)}.")
        self.store, self.object, self.spec, self.watch, self.on_case = store, object, spec, watch or bool(door), on_case or (lambda c: None)
        self.folder, self.door = pathlib.Path(folder).expanduser().resolve(), door
        self.workers = workers or max(1, min(4, (os.cpu_count() or 2) - 1))
        before = store.run.get("folder")
        if before and before != str(self.folder) and pathlib.Path(before).is_dir():
            raise Problem(f"{store.path} holds the results of another folder, {before}. Choose another place for these.")
        if spec == "placeholder" and store.run.get("placeholder_scores") is False:
            raise Problem(f"{store.path} holds the results of a real judge, {store.run['judge']['name']}. Start the tool with that one, --judge FILE.py:{store.run['judge']['name']}, or choose another place for these results.")
        was = store.run.get("object", object)
        if was != object and any(s.get("outcome") for s in store.said().values()):
            raise Problem(f"{store.path} holds your decisions about {OBJECTS[was]['name'].lower()}. Choose that kind, or another place for these results.")
        self.judge = judging.load_judge(spec)[1]
        readers.scan(self.folder, empty=self.watch)  # says at once if the folder is no good
        self.held, self.stopping, self.tried, self.alone, self.settling = Lock(store.path / ".lock"), threading.Event(), set(), set(), {}
        for f in [*(f for n in OURS for f in store.path.glob(f"{n}.*.tmp")), *(store.path / "cases").glob("*.tmp")]:
            f.unlink(missing_ok=True)  # left by one that was killed
        self.pool, self.began, self.finished, self.first, self.again, self.news = None, time.time(), 0, True, threading.Event(), threading.Event()
        store.run.update(format=FORMAT, tool=NAME, folder=str(self.folder), object=object, judge={k: self.judge[k] for k in ("name", "version")},
                         placeholder_scores=self.judge["placeholder"], cuts=self.judge["cuts"], started=now())
        if door:
            door.came = self.came
        self.todo = collections.deque(self.look())
        self.status("running")
        self.thread = threading.Thread(target=self.go, daemon=True)

    def start(self):
        self.thread.start()
        return self

    def alive(self):
        return self.thread.is_alive()

    def status(self, status, error=None):
        with self.store.lock:
            self.store.run.update(status=status, error=error)
            self.store.moved = time.time()
            self.store.write()

    def look(self, busy=()):
        with self.door.lock if self.door else contextlib.nullcontext():  # no upload is moved in while we look
            if self.door:
                self.door.finish()
            return self.plan(readers.scan(self.folder, empty=self.watch), busy)

    def plan(self, found, busy):
        """The cases still to judge. A case is done when the same files were judged by the same judge. One that failed gets another
        chance in a new run, as the disk or the judge may have recovered."""
        here, todo = {case["id"] for case in found["cases"]}, []
        gone = [id for id in self.store.cases if id not in here]
        with self.store.lock:
            for id in [id for id in gone if self.store.cases[id]["status"] not in ("done", "failed") and id not in busy]:
                gone.remove(id); del self.store.cases[id], self.store.revs[id]
        self.store.run["notes"] = found["notes"] + ([f"{len(gone)} image{'s are' if len(gone) > 1 else ' is'} no longer in the folder. The results are kept."] if gone else [])
        for case in found["cases"]:
            if case["id"] in busy:
                continue
            posted = bool(self.door) and case["id"] in self.door.posted
            if posted:
                self.door.posted.remove(case["id"])
            self.about(case)
            old = self.store.cases.get(case["id"], {})
            case["stale"] = self.stale(old, case["files"])
            case["whole"] = posted or old.get("whole") and old["files"] == case["files"]
            same = old.get("files") == case["files"] and old.get("judge") == self.judge["version"]
            if same and (old["status"] == "done" and "problem" not in old or old["status"] in ("done", "failed") and (case["id"], case["files"]) in self.tried):
                continue
            if self.watch and not case["whole"] and not self.arrived(case, found["sources"]):
                continue
            self.tried.add((case["id"], case["files"]))
            if not (same and old["status"] in ("done", "failed")):  # one that had a problem stays on the list while it is tried again
                self.store.put(self.waits(case))
            todo.append(case)
        self.first = False
        return todo

    def about(self, case):
        case["seen"] = [readers.identity(f) for f in (case["image"], *(f for _, f in case["masks"]))]
        case["files"] = readers.fingerprint(case, self.object)

    def waits(self, case):
        return {"id": case["id"], "status": "waiting", "object": self.object, "files": case["files"], **{k: case[k] for k in ("stale", "whole") if case.get(k)}}  # whole: it came in one upload, so nothing is late

    @staticmethod
    def stale(old, files, together=False):
        """The masks that were made for an image which has been replaced since. together: the lab sent them with the new image."""
        (was, masks), (image, now_) = readers.parts(old.get("files")), readers.parts(files)
        if was and was != image:
            return [] if together else sorted({*old.get("stale", ()), *masks.values()} & set(now_.values()))
        return sorted(set(old.get("stale", ())) & set(now_.values()))

    def came(self, case, together):
        """An upload for this case is in the folder. From now on its old result counts for nothing: nobody can decide about it any more."""
        self.about(case)
        with self.store.lock:
            old = self.store.cases.get(case["id"], {})
            case["stale"], case["whole"] = self.stale(old, case["files"], together), True
            if old.get("files") != case["files"]:
                self.store.put(self.waits(case))
        self.news.set()
        return case["files"]

    def arrived(self, case, sources):
        """Is a new case all there? Its files must have stopped changing, and late masks get half a minute. A mask that was made for
        the image before is as good as missing. When the tool starts, the age of the files says it."""
        need = 3 if len(case["masks"]) >= len(sources) and not case["stale"] else 30
        if self.first:
            if time.time() - max(max(x[3:]) / 1e9 if x else 1e99 for x in case["seen"]) >= need:
                return True
        files, since = self.settling.get(case["id"], (None, 0))
        if files != case["files"]:
            self.settling[case["id"]] = case["files"], time.time()
            return False
        return time.time() - since >= need

    def go(self):
        """For a lab nobody may be there to press a button, so a run that failed tries again by itself."""
        try:
            for pause in itertools.chain((5, 15, 30), itertools.repeat(60)):
                if self.cycle() or not self.door:
                    return
                self.again.wait(pause)
                self.again.clear()
                if self.stopping.is_set():
                    return
        finally:
            self.held.close()

    def cycle(self):
        """Judge until there is nothing left to do, or until stopped. False if something went wrong."""
        busy = {}
        try:
            if self.store.run["status"] == "failed":
                self.todo = collections.deque(self.look())
                self.status("running")
            while not self.stopping.is_set():
                while self.todo and self.room(busy):
                    self.submit(self.todo.popleft(), busy)
                if busy:
                    for f in wait(busy, timeout=.5, return_when=FIRST_COMPLETED).done:
                        if f in busy:
                            self.collect(f, busy)
                elif not self.watch:
                    self.status("finished")
                    return True
                else:
                    if self.store.run["status"] != "watching":
                        self.status("watching")
                    self.news.wait(2)  # an upload ends the wait
                    self.news.clear()
                if self.watch and not self.todo:
                    self.todo.extend(self.look({b["id"] for b in busy.values()}))
                    if self.todo and self.store.run["status"] != "running":
                        self.began, self.finished = time.time(), 0
                        self.status("running")
                self.store.write(force=False) if busy else None
            self.put_back(busy)
            self.status("paused")
            return True
        except Exception as e:
            import errno, traceback
            if not isinstance(e, (Problem, OSError)):
                traceback.print_exc()
            self.put_back(busy)
            try:
                self.status("failed", "The disk is full." if getattr(e, "errno", None) == errno.ENOSPC else str(e) if isinstance(e, Problem) else f"{type(e).__name__}: {e}")
            except OSError:  # nothing can be written any more. The page still hears it from memory
                self.store.run.update(status="failed", error="Results can no longer be saved. Is the disk full, or was it taken out?")
            return False
        finally:
            self.kill()

    def room(self, busy):
        """Big cases run alone, so memory stays bounded. So does a case that was running when a process died."""
        case = self.todo[0]
        if "big" not in case:
            n, width = readers.voxels(case["image"])
            case["big"] = n * (width + len(case["masks"])) > 200e6
        big = lambda c: c["big"] or c["id"] in self.alone
        return not busy or len(busy) < self.workers and not big(case) and not any(map(big, busy.values()))

    def submit(self, case, busy):
        if not self.folder.is_dir():
            raise Problem(f"The folder {self.folder} cannot be found any more.")
        if self.watch and not self.unchanged(case):  # it is found again, as it is now, with the next look
            return
        self.pool = self.pool or ProcessPoolExecutor(self.workers, multiprocessing.get_context("spawn"), judging.start_worker)
        with self.store.lock:
            old = self.store.cases.get(case["id"], {})
            if old.get("status") == "waiting":
                self.store.put({**old, "status": "running"})
            self.store.moved = time.time()
        sent = {k: case[k] for k in ("id", "image", "masks", "files", "stale")}
        try:
            busy[self.pool.submit(judging.work, sent, self.object, self.spec, str(self.store.path / "cases"))] = case
        except BrokenProcessPool:  # it broke a moment ago, and the cases in it are about to say so
            self.kill()
            self.todo.appendleft(case)

    def collect(self, f, busy):
        case = busy.pop(f)
        try:
            entry = f.result()
        except BrokenProcessPool:
            lost = [case, *busy.values()]
            busy.clear()
            self.kill()
            if len(lost) > 1:  # one of these did it. Run each by itself to find out which
                self.alone.update(c["id"] for c in lost)
                self.todo.extendleft(reversed(lost))
                return
            entry = self.crashed(case)
        with self.store.lock:
            if self.watch and not self.unchanged(case):  # replaced meanwhile, if only for a moment, so this may be about other files. Judge it again
                (self.store.path / "cases" / f"{entry['file']}.json").unlink(missing_ok=True)
                if self.store.cases.get(case["id"], {}).get("files") == case["files"]:
                    self.store.put(self.waits(case))
                return
            self.store.put(entry)
            self.finished += 1
            self.store.moved = time.time()
            self.store.write(force=False)
        self.on_case(entry)

    @staticmethod
    def unchanged(case):
        return [readers.identity(f) for f in (case["image"], *(f for _, f in case["masks"]))] == case["seen"]

    def crashed(self, case):
        entry = {"id": case["id"], "file": judging.file_name(case["id"]), "status": "failed", "object": self.object, "files": case["files"], "judge": self.judge["version"],
                 "placeholder_scores": self.judge["placeholder"], "classes": OBJECTS[self.object]["classes"], "masks": [], "order": [], "verdict": dict.fromkeys(MODES, "review"),
                 "why": "The judge crashed on this case.", "error": "Its process stopped without a message. Often the computer ran out of memory.",
                 "fix": "Fix the judge, or close other programs, and run the tool again.", "seconds": 0}
        swap_in(self.store.path / "cases" / f"{entry['file']}.json", json.dumps(entry, separators=(",", ":")).encode())
        return entry

    def put_back(self, busy):
        self.kill()
        with self.store.lock:
            for c in list(self.store.cases.values()):
                if c["status"] == "running":
                    self.store.put({**c, "status": "waiting"})

    def kill(self):
        if self.pool:
            for p in list((self.pool._processes or {}).values()):
                p.kill()
            self.pool.shutdown(wait=True, cancel_futures=True)
            self.pool = None

    def stop(self):
        """Stop now. A case that was half done is judged again next time."""
        self.stopping.set()
        self.again.set()
        self.news.set()
        if self.thread.ident:
            self.thread.join()
