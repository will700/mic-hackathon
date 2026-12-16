"""The two ends that a lab's own software holds: cases come in by web call (Door), decisions go out to the lab's address (Outbox).

    FOLDER/.incoming/   uploads that are not complete yet
    FOLDER/replaced/    files that a newer upload took the place of. Nothing a lab sent is ever deleted
    results/messages.jsonl   every message made, and every one delivered. Lines are only ever added
"""
import base64, email, email.utils, http.client, json, os, pathlib, re, secrets, shutil, ssl, threading, time, unicodedata, urllib.parse
from . import Problem, readers
from .results import Lock, add_lines, now, read_lines

LIMIT = 1_000_000_000  # bytes in one upload. Bigger volumes go through the folder
MOST = 100             # files in one upload
TIFF = (b"II*\0", b"MM\0*", b"II+\0", b"MM\0+")


def ready(folder):
    """The folder to watch, with images and masks in it. Made if it is not there yet."""
    folder = pathlib.Path(folder).expanduser().resolve()
    try:
        folder.mkdir(parents=True, exist_ok=True)
        inside = {f.name for f in folder.iterdir() if not f.name.startswith(".")}
        if not {"images", "masks"} <= inside and inside - {"images", "masks", "results", "replaced"}:
            # Not only to be tidy: with an images folder in it, one of the hackathon's sets would no longer open as what it is
            raise Problem(f"{folder} has other things in it. Choose an empty folder, or one that holds the folders images and masks.")
        for name in ("images", "masks", ".incoming"):
            (folder / name).mkdir(exist_ok=True)
        if len({(folder / name).stat().st_dev for name in ("images", "masks", ".incoming")}) > 1:
            raise Problem("The folders images and masks must be on the same disk as the folder they are in.")  # or a file could not be moved there in one step
    except OSError as e:
        raise Problem(f"{folder} cannot be used: {e.strerror or e}.")
    return folder


def plain_name(name, what):
    """A name from outside that becomes a file name here. Refused, not repaired: two names must never turn into one."""
    name = unicodedata.normalize("NFC", name)
    if not name:
        raise Problem(f"{what} is empty.")
    if len(name) > 100 or len(name.encode("utf-8", "replace")) > 200:
        raise Problem(f"{what} is too long. Use at most 100 characters.")
    if any(unicodedata.category(c)[0] == "C" or c in '/\\:*?"<>|' for c in name) or name[0] in ". " or name[-1] in ". " or re.fullmatch(r"(con|prn|aux|nul|com\d|lpt\d)(\..*)?", name, re.I):
        raise Problem(f"{what} cannot be used as a file name. Use letters, numbers, - and _.")
    if name.lower().endswith((".tif", ".tiff")):
        raise Problem(f"{what} ends in .tif. Leave that out.")
    return name


def alike(a, b):
    """On a Mac or Windows these two are the same file."""
    return unicodedata.normalize("NFC", a).casefold() == unicodedata.normalize("NFC", b).casefold()


class Body:
    """A multipart/form-data upload, read piece by piece, so its size does not matter. Python has no reader for this that does not
    load all of it into memory."""
    def __init__(self, f, size, boundary):
        self.f, self.left, self.mark, self.buffer = f, size, b"\r\n--" + boundary.encode("latin-1", "replace"), b"\r\n"  # the first mark has no line before it

    def more(self):
        got = self.f.read1(min(self.left, 1 << 16)) if self.left else b""
        if not got:
            raise Problem("The upload stopped before its end.")
        self.left -= len(got)
        self.buffer += got

    def until(self, mark):
        """What comes before the mark, in pieces. Afterwards the buffer starts behind it."""
        while (at := self.buffer.find(mark)) < 0:
            safe = len(self.buffer) - len(mark) + 1  # the mark may be half here
            if safe > 0:
                yield self.buffer[:safe]
                self.buffer = self.buffer[safe:]
            self.more()
        yield self.buffer[:at]
        self.buffer = self.buffer[at + len(mark):]

    def little(self, mark, most):
        out = b""
        for piece in self.until(mark):
            out += piece
            if len(out) > most:
                raise Problem("The upload has a field that is too long.")
        try:
            return out.decode()
        except UnicodeDecodeError:
            raise Problem("The upload has a name in it that is not UTF-8 text.")

    def fields(self):
        """(name, file name or None) for each field. Its content must be read before the next one."""
        for _ in self.until(self.mark):
            pass
        while True:
            while len(self.buffer) < 2:
                self.more()
            if self.buffer[:2] == b"--":
                break
            about = email.message_from_string(self.little(b"\r\n\r\n", 8000).strip())
            name, file = about.get_param("name", header="content-disposition"), about.get_filename()
            yield email.utils.collapse_rfc2231_value(name or ""), file
        while self.left:  # or it would be taken for the start of the next request
            self.more()
            self.buffer = b""


def tag(files):
    """The short form of a case's fingerprint that the lab sees: in the answer to an upload, and in each message about it."""
    return readers.short(files, 12)


class Door:
    """POST /cases. An upload is saved beside the folder's images, and moved in among them only when it is complete. From there on it
    is a case like any other: the run finds it in the folder. The run looks only while it holds the lock, so it never sees half a case."""
    def __init__(self, folder):
        self.folder, self.lock, self.posted = folder, threading.Lock(), set()  # posted: complete as they are, no need to wait for late masks
        self.run = None  # told at once when a case has new files
        self.incoming = folder / ".incoming"
        self.held = Lock(folder / ".incoming.lock")
        for half in self.incoming.glob("*.part"):  # the tool was killed during the upload. The lab got no answer, so it sends it again
            shutil.rmtree(half, ignore_errors=True)

    def take(self, f, size, boundary):
        """Save one upload. Returns {"case": its name, "files": which files it has now}, once they are on disk and in the folder."""
        part = self.incoming / f"{time.strftime('%Y-%m-%d_%H-%M-%S')}-{secrets.token_hex(3)}.part"
        part.mkdir()
        try:
            case, sources = self.unpack(Body(f, size, boundary), part)
            with self.lock:
                self.finish()  # should an earlier one have failed half-way
                case = self.known(case, sources)
                for k, source in enumerate(sources):
                    to = part / ("images" if source is None else f"masks/{source}") / f"{case}.tif"
                    to.parent.mkdir(parents=True)
                    os.rename(part / str(k), to)
                os.rename(part, part.with_suffix(""))  # from here on it counts, also if the tool is killed
                self.posted.add(case)
                try:
                    self.finish()
                    files = self.run and self.run.came(case)
                except (OSError, Problem):  # it is safe on disk, so the answer is yes. The run moves it in later
                    files = None
                    if self.run:
                        self.run.unsure(case)
            return {"case": case, "files": files and tag(files)}
        finally:
            shutil.rmtree(part, ignore_errors=True)

    def unpack(self, body, part):
        """The files of an upload, saved as 0, 1, 2. Returns the case's name and the source of each file, None for the image."""
        case, named, sources = None, "", []
        for name, file in body.fields():
            if file is None:
                if name != "case":
                    raise Problem(f"The field {name[:100]} holds text and not a file. With curl, put an @ in front of the file's name.")
                if case is not None:
                    raise Problem("The upload has two names for the case.")
                case = plain_name(body.little(body.mark, 2000), "The name of the case")
                continue
            if name == "case":
                raise Problem("The field case is for the name of the case, not for a file.")
            source = None if name == "image" else plain_name(name, f"The mask name {name[:100]!r}")
            if any(source is s or source and s and alike(source, s) for s in sources):
                raise Problem(f"The upload has two files for {name}.")
            if len(sources) == MOST:
                raise Problem(f"The upload has more than {MOST} files.")
            if source is None:
                named = file
            with open(part / str(len(sources)), "wb+") as out:
                for piece in body.until(body.mark):
                    out.write(piece)
                out.seek(0)
                if out.read(4) not in TIFF:
                    raise Problem(f"The file for {name} is not a TIFF.")
                out.flush()
                os.fsync(out.fileno())
            sources.append(source)
        if not any(sources):
            raise Problem("There is no mask. Send each mask in a field with the name of its model, for example model_1.")
        if case is None:
            if None not in sources:
                raise Problem("There is no image. To add masks to a case you sent before, put its name in the field case.")
            if not re.search(r"\.tiff?$", named or "", re.I):  # many programs call every upload "image" or "blob", and then each would take the place of the last
                raise Problem("The case has no name. Put one in the field case.")
            case = plain_name(re.sub(r"\.tiff?$", "", named, flags=re.I), "The image's file name")
        return case, sources

    def known(self, case, sources):
        """The case's name as the folder has it. Refuses a name that would land on the files of another case."""
        there = self.like(self.folder / "images", case)
        if len(there) > 1 or there and unicodedata.normalize("NFC", there[0].stem) != case:
            raise Problem(f"The name {case} is too close to {' and '.join(sorted(f.name for f in there))[:300]}, which is already here. Use another name.")
        if not there and None not in sources:
            raise Problem(f"There is no case called {case}, so send its image too, in the field image.")
        for d in (self.folder / "masks").iterdir():
            if not d.is_dir() and any(s and alike(d.name, s) for s in sources):
                raise Problem(f"There is a file called {d.name} in the folder masks, so no model can have that name.")
        for d in self.models():
            for s in sources:
                if s and alike(d.name, s) and unicodedata.normalize("NFC", d.name) != s:
                    raise Problem(f"The mask name {s} is too close to {d.name}, which is already here. Use one of the two.")
        return there[0].stem if there else case

    def models(self):
        return [d for d in (self.folder / "masks").iterdir() if d.is_dir() and not d.name.startswith(".")]

    @staticmethod
    def like(place, case):
        return [f for f in place.iterdir() if not f.name.startswith(".") and f.suffix.lower() in (".tif", ".tiff") and alike(f.stem, case)] if place.is_dir() else []

    def finish(self):
        """Move complete uploads into the folder. Also the one that was on its way when the tool was killed: everything old goes before
        the new image comes, and the image comes before the masks, so it can be done again from any point."""
        for new in sorted(d for d in self.incoming.glob("*") if d.is_dir() and d.suffix != ".part"):
            for f in [f for f in (*new.glob("images/*"), *new.glob("masks/*/*")) if not f.name.startswith("._")]:  # a Mac leaves those beside files on some disks
                to = self.folder / f.relative_to(new)
                places = [to.parent, *self.models()] if to.parent.name == "images" and to.parent.parent == self.folder else [to.parent]
                for old in [old for p in places for old in self.like(p, f.stem)]:
                    keep = self.folder / "replaced" / new.name / old.relative_to(self.folder)
                    keep.parent.mkdir(parents=True, exist_ok=True)
                    os.rename(old, keep)
                to.parent.mkdir(exist_ok=True)
                os.rename(f, to)
            shutil.rmtree(new)


HELD = {"changed": "A person decided about this image before, and the files have changed since.", "sent back": "A person sent this same image back before.",
        "turned down": "The best mask is one that a person turned down before.", "mistake": "A person found a mistake in the mask the tool ranks first.",
        "old masks": "The image changed after its masks came, so they may not belong to it."}


def message(store, c, said, mode):
    """What the lab is told about a case. "files" says which files it is about: the same word as in the answer to the upload."""
    outcome, by, mask, step, tool = store.decision(c, said, mode)
    if by == "person":
        why = ("A person corrected it and accepted it." if said.get("corrected") else "A person accepted it.") if outcome == "accept" else f"A person asked for {'a new image' if step == 'image again' else 'new masks'}."
    elif outcome == "review" and said.get("held") in HELD and (tool == "accept" or said["held"] == "changed"):
        why = HELD[said["held"]]
    else:
        why = c["why"] if outcome != "accept" else "The best mask scores above the limit of this mode."  # the judge's sentence can be a question
    return {"event": "needs_person" if outcome == "review" else "decided", "case": c["id"], "version": None, "files": tag(c["files"]), "outcome": outcome, "mask": c["masks"][mask - 1]["source"] if mask else None,
            "decided_by": by or None, "next_step": step or None,
            "corrected": {k: said["corrected"][k] for k in ("places", "pixels")} if outcome == "accept" and said.get("corrected") else None, "mode": mode, "why": why, "placeholder_scores": c["placeholder_scores"]}


def corrected(store, name):
    """The corrected mask that holds now, as a TIFF file, or None."""
    with store.lock:
        store.listen()
        name = next((id for id in store.cases if unicodedata.normalize("NFC", id) == name), name)
        said = store.said(name).get(name, {}) if name in store.cases else {}
        file = store.path / said["corrected"]["file"] if said.get("outcome") == "accept" and said.get("corrected") else None
        return file.read_bytes() if file and file.is_file() else None


def ask(store, outbox, name):
    """What holds now for one case, for GET /cases/<name>. The same as the newest message, or that it has not been judged yet."""
    if outbox:
        outbox.make()
    with store.lock:
        store.listen()
        name = next((id for id in store.cases if unicodedata.normalize("NFC", id) == name), name)
        c = store.cases.get(name)
        if not c:
            raise Problem(f"There is no case called {name[:100]}.")
        if c["status"] not in ("done", "failed"):
            return {"event": "waiting", "case": name, "files": tag(c["files"]) if c["status"] != "moving" else None}
        told = outbox and outbox.last.get(name)
        return told["message"] if told and told["message"]["files"] == tag(c["files"]) else message(store, c, store.said(name).get(name, {}), store.mode())


class Outbox:
    """Tells the lab what was decided. What to tell is worked out from the results, by comparing each case with the last message about
    it. So it does not matter who decided, in which window, or whether this was running at the time."""
    SAME = ("outcome", "mask", "decided_by", "next_step", "corrected", "placeholder_scores")

    def __init__(self, store, address):
        try:
            assert address.isascii() and address.isprintable() and " " not in address
            self.url = urllib.parse.urlsplit(address)
            assert self.url.scheme in ("http", "https") and self.url.hostname
            self.to = f"{self.url.scheme}://{self.url.hostname}{f':{self.url.port}' if self.url.port else ''}"  # all that is ever shown: the rest may hold a secret
        except (AssertionError, ValueError):
            raise Problem("The address after --notify cannot be used. It must look like https://lab.example/decisions.")
        self.store, self.file, self.held = store, store.path / "messages.jsonl", Lock(store.path / ".notify.lock")
        self.last, self.waiting, self.looked, self.making, self.stopping = {}, {}, None, threading.Lock(), threading.Event()  # waiting: the newest message about a case, if it has not arrived
        self.down, self.later = (0, 1, None), {}  # (not before, then wait this long, what is wrong): for the whole address, and for a case it refuses
        for line in read_lines(self.file):
            try:
                if line["kind"] == "message":
                    self.last[line["message"]["case"]] = self.waiting[line["message"]["case"]] = line
                elif line["case"] in self.waiting and self.waiting[line["case"]]["message"]["version"] == line["version"]:
                    del self.waiting[line["case"]]
            except (KeyError, TypeError):
                pass
        self.thread = threading.Thread(target=self.go, daemon=True)

    def start(self):
        self.thread.start()
        return self

    def go(self):
        """Send each case's newest message. If nobody answers, all wait. If the lab's software refuses one, only that case waits."""
        while not self.stopping.wait(.3):
            try:
                self.make()
                for case in list(self.waiting):
                    if self.stopping.is_set() or time.monotonic() < self.down[0]:
                        break
                    due, pause, _ = self.later.get(case, (0, 1, None))
                    if time.monotonic() < due:
                        continue
                    self.make()  # a person may have decided a moment ago. Never send what is already out of date
                    line, c = self.waiting.get(case), self.store.cases.get(case)
                    if not c or c["status"] not in ("done", "failed") or tag(c["files"]) != line["message"]["files"]:
                        continue  # the case has new files, is judged again, or its image is gone. What we know about it is out of date
                    trouble, code = self.send(line["message"])
                    if not trouble:
                        if self.waiting.get(case) is line:
                            del self.waiting[case]  # before it is written down: if that fails, better twice after a restart than again and again now
                        self.later.pop(case, None)
                        self.down = 0, 1, None
                        add_lines(self.file, [{"time": now(), "kind": "delivered", "case": case, "version": line["message"]["version"]}])
                    elif code:
                        self.later[case], self.down = (time.monotonic() + pause, min(2 * pause, 60), trouble), (0, 1, None)
                    else:
                        self.down = time.monotonic() + self.down[1], min(2 * self.down[1], 60), trouble
                        if self.waiting.get(case) is line:  # another one is tried next, in case it is only this one
                            self.waiting[case] = self.waiting.pop(case)
            except OSError:
                pass  # the disk is full or gone, which the run reports. Nothing is lost, as it is all worked out again

    @property
    def trouble(self):
        """What the page says is wrong, or None."""
        stuck = dict(self.later)
        if self.down[2] or not stuck:
            return self.down[2]
        case, (*_, wrong) = next(iter(stuck.items()))
        return f"{wrong} to the message about {case}" if len(stuck) == 1 else f"{wrong} to the messages about {len(stuck)} images"

    def make(self):
        """A message for each case whose outcome is not the one the lab was last told, or that was judged again on new files."""
        s, new = self.store, []
        with self.making:
            with s.lock:
                s.listen()  # the person may be deciding in another process
                state = s.rev, s.heard
                if state == self.looked:
                    return
                said, mode = s.said(), s.mode()
                for c in s.judged():
                    m, old = message(s, c, said.get(c["id"], {}), mode), self.last.get(c["id"])
                    if not old or old["message"].get("files") != m["files"] or any(old["message"].get(k) != m[k] for k in self.SAME):
                        m["version"] = old["message"]["version"] + 1 if old else 1
                        new.append({"time": now(), "kind": "message", "message": m})
            if new:
                add_lines(self.file, new)  # on disk before it is sent, so a version is never used for two things
                for line in new:
                    case = line["message"]["case"]
                    self.last[case] = self.waiting[case] = line
                    self.later.pop(case, None)
            self.looked = state

    def send(self, message):
        """(None, 204) if it arrived, else what is wrong and the error it answered with, if it did. At most 15 seconds in all, also for
        an address that answers one letter at a time."""
        out = []
        t = threading.Thread(target=lambda: out.append(self.call(message)), daemon=True)
        t.start()
        t.join(15)
        return out[0] if out else ("does not answer", None)

    def call(self, message):
        """Not urllib: that follows a redirect, and would take the page it ends on for a yes."""
        u, headers = self.url, {"Content-Type": "application/json"}
        if u.username:
            headers["Authorization"] = "Basic " + base64.b64encode(f"{urllib.parse.unquote(u.username)}:{urllib.parse.unquote(u.password or '')}".encode()).decode()
        try:
            c = (http.client.HTTPSConnection if u.scheme == "https" else http.client.HTTPConnection)(u.hostname, u.port, timeout=10)
            try:
                c.request("POST", (u.path or "/") + (f"?{u.query}" if u.query else ""), json.dumps(message, ensure_ascii=False).encode(), headers)
                code = c.getresponse().status
            finally:
                c.close()
        except ssl.SSLCertVerificationError:
            return "has a certificate that this computer does not trust", None
        except Exception:  # whatever it is, it did not arrive. Not printed, as the address could be in the text
            return "does not answer", None
        return (None, code) if 200 <= code < 300 else (f"answers with error {code}", code)
