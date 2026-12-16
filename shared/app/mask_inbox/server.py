"""The page's server. It listens on this computer only, and hands out three things: the page, the results folder that is open, and the
list of what is inside a folder the person chose. For a lab it also takes in cases, here and, with a password, at a second address."""
import hmac, http.server, json, os, pathlib, re, secrets, shlex, shutil, socket, subprocess, sys, tempfile, threading, time, unicodedata, urllib.parse
from . import FORMAT, HERE, NAME, OBJECTS, SECRET, Problem, docs, judging, lab, readers
from .results import Lock, Runner, Store

WEB = {"/": "index.html", "/app.js": "app.js", "/connect.js": "connect.js", "/style.css": "style.css"}
DOCS = {"html": "text/html", "js": "text/javascript", "css": "text/css", "md": "text/plain", "json": "application/json", "webp": "image/webp"}  # the docs folder is also a website of its own. Not from mimetypes: on Windows any program can change what that says, and then the page stays empty
PICTURE = re.compile(r"/results/cases/([A-Za-z0-9_-]+\.(?:webp|thumb\.webp|masks\.gz))")
QUIET = 60  # seconds without news before the page says so, or five times the slowest case so far if that is longer


def has_screen():
    """Can a window of this computer be seen by the person? Not in a container, and not over SSH."""
    if os.environ.get(f"{NAME.upper()}_HOST") or os.environ.get("SSH_CONNECTION"):
        return False
    return sys.platform == "darwin" or os.name == "nt" or bool((os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")) and shutil.which("xdg-open"))


def show_folder(path):
    if os.name == "nt":
        os.startfile(path)
    else:
        subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", str(path)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


class Chunks:
    """A download of which nobody knows the length beforehand. Without its end the browser says that it failed."""
    def __init__(self, out):
        self.out = out

    def write(self, data):
        if len(data):  # nothing at all would mean the end
            self.out.write(b"%x\r\n" % len(data) + data + b"\r\n")
        return len(data)

    def flush(self):
        pass


class App:
    """What is open now: one results folder, and the run that fills it if this process started one. The sample is a second App of its
    own, with its own page under /sample/, so whatever a person tries there cannot reach what they have open."""
    def __init__(self, spec="built-in", workers=None, results=None, sample=True):
        self.secret = os.environ.pop(SECRET, "").strip()  # popped, so a judge does not see it, and before the sample's App looks for it
        self.sample, self.temporary = App("sample", sample=False) if sample else None, None  # always our own judge, as the tour needs a case it asks about
        self.spec, self.workers, self.results = spec, workers, results
        self.store, self.runner, self.boot, self.lock, self.choosing = None, None, "", threading.RLock(), threading.Lock()
        self.door, self.outbox, self.given, self.address, self.outside = None, None, False, None, None  # only for a lab. given: the address came with the command. outside: the port for other computers

    def try_sample(self):
        """The images that come with the tool, fresh each time, with results in a temporary folder."""
        with self.sample.lock:
            try:
                old, before, new = self.sample.temporary, self.sample.store, tempfile.TemporaryDirectory(prefix=f"{NAME}-sample-", ignore_cleanup_errors=True)
            except OSError as e:
                raise Problem(f"The sample needs a place for temporary files, and there is none: {e.strerror or e}. Is the disk full?")
            self.sample.open(HERE / "sample", "lamella", pathlib.Path(new.name) / "results")
            self.sample.temporary = new
            if old:
                before.approved.stop()
                old.cleanup()

    def serve(self, folder, object, mode=None, notify=None, results=None):
        """For a lab: watch a folder, take in cases by web call, and tell the lab's address what was decided. All of it, or nothing changes."""
        folder, held = lab.ready(folder), []
        store = Store(results or self.results or folder / "results", create=True)
        try:
            address = notify or lab.kept(store.path)["address"]
            outbox = lab.Outbox(store, address, self.signs(store, address)); held.append(outbox)
            door = lab.Door(folder); held.append(door)
            if mode and mode != store.mode():
                store.say([{"kind": "mode", "mode": mode}])
            runner = Runner(store, folder, object, self.spec, self.workers, door=door).start()
        except BaseException:
            for x in held:
                x.held.close()
            raise
        self.store, self.outbox, self.door, self.given, self.address, self.runner, self.boot = store, outbox, door, bool(notify), address, runner, secrets.token_hex(4)
        outbox.start()  # not before the run has looked at the folder: it knows which results are out of date

    def signs(self, store, address, **more):
        if address:
            lab.where(address)
        if self.secret:
            lab.key(self.secret)
            if more and address:
                lab.keep(store.path, {**lab.kept(store.path), "address": address})
            return {"secret": self.secret, "shown": True, "old": []}
        return lab.signing(store.path, address, **more) if address else None

    def connect(self, folder, object):
        """The same from the page, while the tool is running: for the folder that is open, with what is judged and decided there, or for another."""
        with self.lock:
            if not self.sample:
                raise Problem("The sample cannot be connected to a lab.")
            if self.door:
                raise Problem(f"This window works for your lab already, on {self.door.folder}.")
            folder = pathlib.Path(folder.strip().strip("'\"")).expanduser()
            if not folder.is_absolute():
                raise Problem("Paste the whole path of the folder, from the start.")
            if object not in OBJECTS:
                raise Problem("Choose what is in the images.")
            folder = lab.ready(folder)
            if self.runner:
                self.runner.stop()  # nothing is lost: the new run carries on where it was
            self.serve(folder, object, results=self.store.path if self.store and self.store.run.get("folder") == str(folder) else None)

    def notify(self, address):
        """Set the lab's address, or with "" take it away. On disk first, so what the page was told also holds after a restart."""
        with self.lock:
            if not self.door:
                raise Problem("Connect your lab first.")
            if self.given:
                raise Problem("The address came with the command that started the tool, after --notify. Change it there.")
            address = address.strip()
            if not address:
                lab.forget(self.store.path)
            self.outbox.point(address, self.signs(self.store, address, use=True) if address else None)
            self.address = address

    def reveal(self, new=False):
        """The secret that signs messages to the lab, shown once. With new, another one takes its place."""
        with self.lock:
            if not self.door or not self.address:
                raise Problem("Save an address first.")
            if self.secret:
                raise Problem(f"The signing secret came with the command that started the tool, in {SECRET}. Change it there.")
            if new:
                lab.signing(self.store.path, self.address, new=True)
            secret = lab.show(self.store.path, self.address)
            self.outbox.signs = lab.signing(self.store.path, self.address)
            return secret

    def ends(self, port):
        """For the page "Connect your lab": does each end work, and what went through. Never the whole address of the lab."""
        with self.lock:
            store, door, out = self.store, self.door, self.outbox
        run = store.run if store else {}
        if not door:
            here = run.get("folder", "")
            return {"on": False, "folder": here if here and pathlib.Path(here).is_dir() else "", "object": run.get("object")}
        store.listen()
        quote = shlex.quote if os.name != "nt" else '"{}"'.format
        usual = store.path == door.folder / "results"
        went = [{**x, "way": way} for way, some in (("out", out.sent), ("in", store.arrived)) for x in reversed(list(some))]
        return {"on": True, "folder": str(door.folder), "judging": self.judging(), "send": f"http://127.0.0.1:{port}/cases", "examples": lab.examples(port), "outside": self.outside,
                "command": f"{NAME} serve {quote(str(door.folder))} --object {run.get('object')} --port {port}" + ("" if usual else f" --results {quote(str(store.path))}"),
                "to": out.to, "given": self.given, "trouble": out.trouble, "stopped": out.stopped, "waiting": len(out.waiting),
                "secret": out.signs and ("given" if self.secret else "shown" if out.signs["shown"] else "new"),
                "log": sorted(went, key=lambda x: x["time"], reverse=True)[:8], "arrived": store.arrived[-1] if store.arrived else None, "sent": out.sent[-1] if out.sent else None}

    def judging(self):
        """For the lab: is the run at work, or is what it sends only being kept?"""
        return bool(self.runner and self.runner.alive() and self.store.run.get("status") != "failed")

    def close(self):
        if self.outbox:
            self.outbox.stopping.set()
            self.outbox.held.close()
        if self.door:
            self.door.held.close()
        for app in (self, self.sample):
            if app and app.runner:
                app.runner.stop()
            if app and app.temporary:
                app.store.approved.stop()
                app.temporary.cleanup()
            elif app and app.store:
                app.store.approved.settle()

    def show(self, path):
        with self.lock:
            store = Store(path)
            if store.run.get("format") != FORMAT:
                raise Problem(f"These results were made by another version of the tool. Run it again on {store.run.get('folder')}. Your answers and decisions are kept.")
            self.store, self.runner, self.boot = store, None, secrets.token_hex(4)
            store.approved.kick()

    def open(self, folder, object, results=None):
        with self.lock:
            if self.door:
                raise Problem(f"This window works for your lab, on {self.door.folder}. To check another folder, start {NAME} once more.")
            folder = pathlib.Path(folder).expanduser().resolve()
            readers.scan(folder)  # before anything is written
            if self.runner:
                self.runner.stop()
            if results and not pathlib.Path(results).expanduser().is_absolute():
                raise Problem("Paste the whole path of the place for the results, from the start.")
            store = Store(results or self.results or folder / "results", create=True)
            runner = Runner(store, folder, object, self.spec, self.workers)
            self.store, self.runner, self.boot = store, runner.start(), secrets.token_hex(4)

    def go_on(self):
        """Carry on with a run that was paused, stopped or failed."""
        with self.lock:
            if self.runner and self.runner.alive():
                return self.runner.again.set()  # it failed and waits to try again, so do it now
            run = self.store.run
            if judging.load_judge(self.spec)[1]["version"] != run["judge"]["version"]:
                raise Problem(f"This run was made with another judge, {run['judge']['name']}. Continue it with the command that started it.")
            self.runner = Runner(self.store, run["folder"], run["object"], self.spec, self.workers, door=self.door).start()

    def look(self, folder):
        folder = pathlib.Path(folder.strip().strip("'\"")).expanduser()  # people paste paths with quotes around them
        if not folder.is_absolute():
            raise Problem("Paste the whole path of the folder, from the start.")
        found = readers.scan(folder)
        return {"folder": str(folder.resolve()), "images": len(found["cases"]), "most": max(len(c["masks"]) for c in found["cases"]), "sources": found["sources"], "guess": found["guess"], "notes": found["notes"],
                "results": str(pathlib.Path(self.results or folder.resolve() / "results")), "bare": sum(not c["masks"] for c in found["cases"])}

    def state(self, since, boot):
        base = {"name": NAME, "objects": {k: o["name"] for k, o in OBJECTS.items()}}
        with self.lock:
            store, runner = self.store, self.runner
        if not store:
            return {**base, "open": False}
        mine = bool(runner and runner.alive())
        store.listen() if mine else store.refresh()
        store.approved.again()
        with store.lock:
            since = since if boot == self.boot else 0
            run, said, all_ = store.run, store.said(), list(store.cases.values())
            judged = [c for c in all_ if c["status"] in ("done", "failed")]
            status = run.get("status", "stopped")
            if status in ("running", "watching") and not mine:
                try:
                    Lock(store.path / ".lock").close()
                    status = "stopped"  # nobody holds it, so whoever was running has gone
                except (Problem, OSError):
                    if store.run.get("updated") != getattr(store, "told", None):
                        store.told, store.moved = store.run.get("updated"), time.time()
            quiet, slowest = time.time() - store.moved, max([c.get("seconds") or 0 for c in judged], default=0)
            left = len(all_) - len(judged)
            pace = (time.time() - runner.began) / runner.finished if mine and runner.finished >= 3 else None  # a guess from one case is no guess
            return {**base, "open": True, "boot": self.boot, "rev": store.rev, "mode": store.mode(),
                    "run": {"status": status, "mine": mine, "error": run.get("error"), "folder": run.get("folder"), "results": str(store.path), "object": run.get("object"),
                            "judge": run.get("judge", {}).get("name"), "placeholder": run.get("placeholder_scores", True) or any(c["placeholder_scores"] for c in judged), "notes": run.get("notes", []), "other_models": run.get("other_models", False),
                            "warning": store.warning or store.approved.trouble, "approved": {"ready": store.approved.ready, "left": len(store.approved.left), "open": has_screen()}, "serves": bool(self.door), "lab": self.outbox and self.outbox.to and {"to": self.outbox.to, "trouble": self.outbox.trouble, "stopped": self.outbox.stopped, "waiting": len(self.outbox.waiting)}, "total": len(all_), "done": len(judged), "current": [c["id"] for c in all_ if c["status"] == "running"],
                            "quiet": round(quiet) if status == "running" and quiet > max(QUIET, 5 * slowest) else 0, "seconds_left": round(pace * left) if pace else None},
                    "cases": [{**c, "said": said.get(id, {})} for id, c in store.cases.items() if store.revs[id] > since]}

    def choose(self):
        """The computer's own folder window. {"folder": path}, or {"closed": true}, or {"none": true} where there is no such window."""
        if not self.choosing.acquire(blocking=False):
            return {"closed": True}
        try:
            ask = "Choose the folder with your images and masks"
            if sys.platform == "darwin":
                p = subprocess.run(["osascript", "-e", "activate", "-e", f'POSIX path of (choose folder with prompt "{ask}")'], capture_output=True, encoding="utf-8")
                gone = p.returncode and "-128" not in p.stderr  # -128: the person pressed Cancel
            else:
                code = f"import tkinter as t, tkinter.filedialog as f; r = t.Tk(); r.withdraw(); r.attributes('-topmost', True); print(f.askdirectory(title={ask!r}) or '')"
                p = subprocess.run([sys.executable, "-X", "utf8", "-c", code], capture_output=True, encoding="utf-8")
                gone = p.returncode
            path = p.stdout.strip()
            return {"folder": path} if path else {"none": True} if gone else {"closed": True}
        except OSError:
            return {"none": True}
        finally:
            self.choosing.release()


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version, server_version, sys_version = "HTTP/1.1", NAME, ""
    app = None

    def log_message(self, *a):
        pass

    def send(self, body, kind="application/json", code=200, **headers):
        if not isinstance(body, bytes):
            body = json.dumps(body, separators=(",", ":")).encode()
        self.send_response(code)
        for k, v in {"Content-Type": kind, "Content-Length": len(body), "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", "Cross-Origin-Resource-Policy": "same-origin",
                     "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; frame-ancestors 'none'", **{k.replace("_", "-"): v for k, v in headers.items()}}.items():
            self.send_header(k, str(v))
        self.end_headers()
        self.wfile.write(body)

    def ours(self):
        """Only our own page may talk to us. Any website open in the same browser can send requests to this address too."""
        host, origin = self.headers.get("Host", ""), self.headers.get("Origin")  # any port, as a container or an SSH tunnel can give it another one
        return re.fullmatch(r"(127\.0\.0\.1|localhost)(:\d+)?", host) is not None and origin in (None, f"http://{host}")

    def answer(self, act):
        if not self.ours():
            self.close_connection = True
            return self.send({"error": "This address only answers its own page."}, code=403)
        try:
            return act()
        except Problem as e:
            return self.send({"error": str(e)}, code=400)
        except ConnectionError:
            return None  # the page was closed
        except OSError as e:
            return self.send({"error": f"That could not be saved or read. {e.strerror or e}."}, code=500)

    def do_GET(self):
        if self.path == "/healthz":  # for Docker, and programs that watch servers. It says nothing about the images
            ok = not (self.app.store and self.app.store.run.get("status") == "failed")
            return self.send({"ok": ok}, code=200 if ok else 503)
        self.answer(self.tell if self.app.door and self.cases() is not None else self.get)

    def do_POST(self):
        if self.cases() is not None:
            return self.take() if self.ours() else self.refuse("This address only answers programs on this computer, at 127.0.0.1 or localhost. For others, start the tool with --listen.", 403)
        self.answer(self.post)

    def cases(self):
        """"" for /cases, the name for /cases/<name>, None for anything else."""
        path = urllib.parse.unquote(self.path.partition("?")[0]).rstrip("/")
        return "" if path == "/cases" else path[7:] if path.startswith("/cases/") else None

    def tell(self):
        """For the lab's software: is the tool at work, and what holds now for this case."""
        app, name = self.app, unicodedata.normalize("NFC", self.cases())
        name, _, file = name.partition("/")  # a case's name has no / in it
        if file:
            data = file == "corrected" and lab.corrected(app.store, name)
            return self.send(data, "image/tiff") if data else self.send({"error": "There is no corrected mask for this case." if file == "corrected" else "There is nothing here."}, code=404)
        if name:
            try:
                if app.judging():
                    app.runner.check(next((id for id in list(app.store.cases) if unicodedata.normalize("NFC", id) == name), name))
                return self.send({**lab.ask(app.store, app.outbox, name), "judging": app.judging()})
            except Problem as e:
                return self.send({"error": str(e)}, code=404)
        with app.store.lock:
            return self.send({"judging": app.judging(), "waiting": len(app.store.cases) - len(app.store.judged())})

    def take(self):
        """One case from the lab's software."""
        size = self.headers.get("Content-Length") or ""
        self.connection.settimeout(30)  # a sender that has gone quiet
        try:
            if not self.app.door:
                return self.refuse(f"This window does not take cases. Start the tool with {NAME} serve.", 404)
            if self.cases():
                return self.refuse("Send cases to /cases, with the name in the field case.", 404)
            boundary = self.headers.get_boundary()
            if self.headers.get_content_type() != "multipart/form-data" or not boundary:
                return self.refuse("Send the files as multipart/form-data, as curl -F does.")
            if "Transfer-Encoding" in self.headers or not size.isdecimal():
                return self.refuse("Say how long the upload is, in Content-Length.", 411)
            if len(size) > 15 or int(size) > lab.LIMIT:
                return self.refuse(f"The upload is larger than {lab.LIMIT / 1e9:g} GB. Save big volumes in the watched folder instead.", 413)
            return self.send({**self.app.door.take(self.rfile, int(size), boundary), "judging": self.app.judging()}, code=202)
        except Problem as e:
            return self.refuse(str(e))
        except ConnectionError:
            return None  # the sender has gone
        except OSError as e:
            return self.refuse(f"The case could not be saved. {e.strerror or e}.", 500)
        except (ValueError, LookupError, AttributeError, TypeError):  # headers that Python's own reader trips over
            return self.refuse("The upload could not be understood. Send it as multipart/form-data, as curl -F does.")

    def refuse(self, error, code=400, **headers):
        """Say no to an upload. The rest of it is read and thrown away, or the sender sees a broken connection and not the reason."""
        try:
            self.send({"error": error}, code=code, Connection="close", **headers)
            self.connection.shutdown(socket.SHUT_WR)
            until = time.monotonic() + 30
            while time.monotonic() < until and self.rfile.read1(1 << 16):
                pass
        except OSError:
            pass

    def where(self):
        """Who is asked, for what, and with which options. Everything under /sample/ is about the sample."""
        url = urllib.parse.urlsplit(self.path)
        ask = {k: v[0] for k, v in urllib.parse.parse_qs(url.query).items()}
        return (self.app.sample, url.path[7:], ask) if url.path.startswith("/sample/") else (self.app, url.path, ask)

    def get(self):
        app, path, ask = self.where()
        store = app.store
        if path in WEB:
            name = WEB[path]
            return self.send((HERE / "web" / name).read_bytes(), f"{DOCS[name.rpartition('.')[2]]}; charset=utf-8")
        if path == "/llms.txt":
            return self.send(docs(f"http://{self.headers['Host']}/docs/").encode(), "text/plain; charset=utf-8")
        if path == "/docs":
            return self.send(b"", "text/plain", 301, Location="/docs/")
        m = re.fullmatch(rf"/docs/([\w-]+\.({'|'.join(DOCS)}))?", path)
        if m and (f := HERE / "docs" / (m[1] or "index.html")).is_file():
            kind = DOCS[m[2] or "html"]
            return self.send(f.read_bytes(), kind if kind.startswith("image") else f"{kind}; charset=utf-8")
        if path == "/api/state":
            return self.send(app.state(int(ask.get("since", "0")) if ask.get("since", "0").isdigit() else 0, ask.get("boot")))
        if path == "/api/lab":
            return self.send(app.ends(self.server.server_address[1]))
        m = PICTURE.fullmatch(path)
        if store and m:
            f = store.path / "cases" / m[1]
            if f.is_file() and f.resolve().parent == store.path / "cases":  # a link in there may not lead out
                kind = "image/webp" if m[1].endswith("webp") else "application/octet-stream"
                return self.send(f.read_bytes(), kind, Cache_Control="private, max-age=86400")  # the page asks with ?v=, so a new result is a new address
        if store and path == "/results/approved.zip":
            store.approved.settle(look=True)
            return self.pack(store.approved)
        m = re.fullmatch(r"/results/(decisions|scores|answers)\.csv", path)
        if store and m:
            with store.lock:
                return self.send(store.table(m[1]).encode("utf-8-sig"), "text/csv; charset=utf-8", Content_Disposition=f'attachment; filename="{m[1]}.csv"')
        return self.send({"error": "There is nothing here."}, code=404)

    def pack(self, approved):
        """The approved masks as one zip file, made while it is sent."""
        self.send_response(200)
        for k, v in {"Content-Type": "application/zip", "Content-Disposition": 'attachment; filename="approved.zip"', "Transfer-Encoding": "chunked", "Cache-Control": "no-store"}.items():
            self.send_header(k, v)
        self.end_headers()
        out = Chunks(self.wfile)
        try:
            approved.zip(out)
            self.wfile.write(b"0\r\n\r\n")
        except (OSError, ValueError):
            out.write = len  # nothing after this counts, also not what zipfile adds when it is cleaned up
            self.close_connection = True

    def post(self):
        app, path, _ = self.where()
        if not path.startswith("/api/"):
            return self.send({"error": "There is nothing here." + (" Cases go to /cases." if self.app.door else "")}, code=404)
        size = self.headers.get("Content-Length") or "0"
        size = int(size) if size.isdecimal() and len(size) < 9 else 1e9
        if size > 1e6 or self.headers.get_content_type() != "application/json":
            self.close_connection = True
            return self.send({"error": "The page sent something the tool does not understand."}, code=400)
        try:
            ask = json.loads(self.rfile.read(size) or b"{}")
            assert isinstance(ask, dict) and all(isinstance(ask.get(k) or "", str) for k in ("folder", "object", "results", "address"))
        except (ValueError, AssertionError):
            return self.send({"error": "The page sent something the tool does not understand."}, code=400)
        if path == "/api/sample":
            self.app.try_sample()
            return self.send({"ok": True})
        if path == "/api/choose":
            return self.send(app.choose())
        if path == "/api/look":
            return self.send(app.look(ask.get("folder") or ""))
        if path == "/api/open":
            app.open(app.look(ask.get("folder") or "")["folder"], ask.get("object") or "", ask.get("results"))
            return self.send({"ok": True})
        if path == "/api/connect":
            app.connect(ask.get("folder") or "", ask.get("object") or "")
            return self.send({"ok": True})
        if not app.store:
            raise Problem("No folder is open.")
        if path == "/api/folder":
            app.store.approved.kick(look=True)
            try:
                show_folder(app.store.approved.folder)
            except (OSError, subprocess.SubprocessError):
                raise Problem(f"The folder could not be opened. It is here: {app.store.approved.folder}")
            return self.send({"ok": True})
        if path == "/api/address":
            app.notify(ask.get("address") or "")
            return self.send({"ok": True})
        if path == "/api/test":
            if not app.door:
                raise Problem("Connect your lab first.")
            return self.send(app.outbox.test())
        if path == "/api/secret":
            return self.send({"secret": app.reveal(ask.get("new") is True)})
        if path == "/api/pause":
            if app.runner:
                app.runner.stop()
            return self.send({"ok": True})
        if path == "/api/continue":
            app.go_on()
            return self.send({"ok": True})
        if path == "/api/say":
            lines = ask.get("lines")
            if not isinstance(lines, list) or not all(isinstance(x, dict) for x in lines) or len(lines) > 1000:
                raise Problem("That is not an answer.")
            app.store.refresh()
            if app.door and app.judging():
                for id in {x.get("case") for x in lines if isinstance(x.get("case"), str)}:
                    app.runner.check(id)
            app.store.say(lines)
            return self.send({"ok": True})
        return self.send({"error": "There is nothing here."}, code=404)


class Outside(Handler):
    """The second address, for the lab's other computers. With the password, it takes in cases and says what holds for one."""
    timeout, password = 30, b""

    def do_POST(self):
        kind, _, given = self.headers.get("Authorization", "").partition(" ")
        if kind.lower() != "bearer" or not hmac.compare_digest(given.strip().encode("latin-1", "replace"), self.password):
            return self.refuse("The password is missing or wrong. Send it as Authorization: Bearer and the password.", 401, WWW_Authenticate="Bearer")
        if self.cases() is None:
            return self.refuse("This address only knows /cases.", 404)
        self.take() if self.command == "POST" else self.tell()

    do_GET = do_POST


class Server(http.server.ThreadingHTTPServer):
    daemon_threads, allow_reuse_address, request_queue_size = True, os.name != "nt", 128  # the usual 5 is few when a lab sends many cases at once


    def handle_error(self, request, address):
        if not isinstance(sys.exception(), (ConnectionError, TimeoutError)):  # somebody hung up. That is their business, and no error of ours
            super().handle_error(request, address)


class Second(Server):
    """Open to a network, so it never uses up what the run and the page need. Those beyond the limit wait for a moment, then are dropped."""
    def __init__(self, *a):
        self.free = threading.BoundedSemaphore(50)
        super().__init__(*a)

    def process_request(self, request, address):
        if self.free.acquire(timeout=1):
            return super().process_request(request, address)
        self.shutdown_request(request)

    def process_request_thread(self, request, address):
        try:
            super().process_request_thread(request, address)
        finally:
            self.free.release()


def listen(app, where, password):
    """The second address. Not open yet to anyone: the caller starts it."""
    host, _, port = where.rpartition(":")
    if not host or not port.isdecimal():
        raise Problem("Write --listen as HOST:PORT, for example 0.0.0.0:8400.")
    try:
        kind = type("Second", (Second,), {"address_family": socket.AF_INET6 if ":" in host else socket.AF_INET})
        return kind((host.strip("[]"), int(port)), type("Bound", (Outside,), {"app": app, "password": password.encode()}))
    except (OSError, OverflowError) as e:
        raise Problem(f"The tool cannot listen on {where}: {str(getattr(e, 'strerror', None) or e).rstrip('.')}.")


def serve(app, port=None):
    """A server that is ready to run. Without a port it takes the usual one, or any free one if that is taken."""
    handler = type("Bound", (Handler,), {"app": app})
    host = os.environ.get(f"{NAME.upper()}_HOST") or "127.0.0.1"  # only for the inside of a container, which nobody can reach unless Docker passes it on. So it is no option
    for p in (8321, 0) if port is None else (port,):
        try:
            return Server((host, p), handler)
        except (OSError, OverflowError):
            pass
    if port is None:
        raise Problem(f"This computer does not let the tool open a page. Use it without one: {NAME} run FOLDER --object lamella.")
    raise Problem(f"Port {port} is taken or not allowed. Leave out --port and the tool finds a free one.")
