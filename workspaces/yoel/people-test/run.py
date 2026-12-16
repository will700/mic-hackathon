# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["numpy", "tifffile", "imagecodecs", "mrcfile>=1.5", "pillow", "scipy", "scikit-image"]
# ///
"""A test with real people, about 15 minutes: uv run workspaces/yoel/people-test/run.py
It opens the browser. What is asked and why: PLAN.md. The screens are those of the app, in the version APP, so that everybody sees the same."""
import hashlib, io, json, pathlib, random, shutil, subprocess, sys, tarfile, tempfile, threading, time, webbrowser

HERE, ROOT = pathlib.Path(__file__).resolve().parent, pathlib.Path(__file__).resolve().parents[3]
APP = "c10b1d08b4bcf96261714423d5de695aee5b240c"
RESULTS = HERE / "results"


def letter(name):
    """The file gets a letter and not the name. Different for the four of us."""
    return "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[hashlib.sha256(f"mic-0-{name.strip().casefold()}".encode()).digest()[0] % 26]


def app(to):
    """The app as it was when the test was made, with our script beside its own. Without git, or without that version, the one that is here."""
    try:
        tar = subprocess.run(["git", "archive", "--format=tar", APP, "shared/app/mask_inbox", "shared/interface"], cwd=ROOT, capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(tar)) as t:
            t.extractall(to, filter="data")
        version = APP[:7]
    except (OSError, subprocess.CalledProcessError, tarfile.TarError):
        for part in ("shared/app/mask_inbox", "shared/interface"):
            shutil.copytree(ROOT / part, to / part, ignore=shutil.ignore_patterns("sample", "__pycache__"))
        version = "as it is here"
    web = to / "shared/app/mask_inbox/web"
    shutil.copyfile(HERE / "people.js", web / "people.js")
    page = (web / "index.html").read_text(encoding="utf-8")
    (web / "index.html").write_text(page.replace("</html>", '<script src="people.js"></script>\n</html>'), encoding="utf-8")
    sys.path.insert(0, str(to / "shared/app"))
    return version


class Test:
    """Who is here, what they get in which order, and what they said. Saved after each answer, so the test can go on after a break."""
    def __init__(self, version):
        self.key, self.version, self.file, self.said = json.loads((HERE / "set/questions.json").read_text(encoding="utf-8")), version, None, None

    def begin(self, name, knows):
        if not name.strip():
            return {"error": "Type your first name."}
        RESULTS.mkdir(exist_ok=True)
        self.file = RESULTS / f"{letter(name)}.json"
        if self.file.exists():
            self.said = json.loads(self.file.read_text(encoding="utf-8"))
            return self.state()
        rng, order = random.SystemRandom(), {}
        for part, name_ in (("ab", lambda q: q["name"]), ("series", lambda q: q["names"][0])):
            real = [name_(q) for q in self.key[part] if not q["practice"]]
            rng.shuffle(real)
            order[part] = [name_(q) for q in self.key[part] if q["practice"]] + real
        self.said = {"letter": self.file.stem, "knows_the_images": bool(knows), "app": self.version, "system": sys.platform, "order": order, "answers": {}, "done": False}
        self.save()
        return self.state()

    def state(self):
        if not self.said:
            return {"at": None}
        todo = [(part, q) for part in ("ab", "series") for q in self.said["order"][part] if q not in self.said["answers"]]
        part, q = todo[0] if todo else ("done", None)
        of = self.said["order"].get(part, [])
        practice = {x.get("name") or x["names"][0] for x in self.key.get(part, []) if x["practice"]}
        series = {x["names"][0]: x["names"][1:] for x in self.key["series"]}
        return {"at": part, "q": q, "n": of.index(q) + 1 - len(practice) if q else 0, "of": len(of) - len(practice), "practice": q in practice, "others": series.get(q, []), "file": str(self.file), "first": bool(of) and q == of[0], "letter": self.said["letter"]}

    def answer(self, q, what):
        now = self.state()
        if q == now["q"]:  # not twice, after a second press
            self.said["answers"][q] = what
            self.said["done"] = self.state()["at"] == "done"
            self.save()
        return self.state()

    def save(self):
        new = self.file.with_suffix(".new")
        new.write_text(json.dumps(self.said, indent=1), encoding="utf-8")
        new.replace(self.file)


def main(port=None, show=True):
    with tempfile.TemporaryDirectory(prefix="people-test-", ignore_cleanup_errors=True) as tmp:
        tmp = pathlib.Path(tmp)
        test = Test(app(tmp))
        from mask_inbox import FORMAT, server
        server.WEB["/people.js"] = "people.js"
        stores = {}
        for part in ("ab", "series"):
            shutil.copytree(HERE / "set" / part, tmp / part)
            run = json.loads((tmp / part / "run.json").read_text(encoding="utf-8"))
            for n, c in enumerate(random.SystemRandom().sample(run["cases"], len(run["cases"]))):
                c["at"] = n  # the app shows a series in this order, as no image has a score
            (tmp / part / "run.json").write_text(json.dumps({**run, "format": FORMAT}), encoding="utf-8")
            stores[part] = tmp / part
        it = server.App(sample=False)
        it.show(stores["ab"])
        done = threading.Event()

        class Page(server.Handler):
            app = it

            def get(self):
                if self.path == "/people":
                    return self.send(test.state())
                return super().get()

            def post(self):
                if self.path != "/people":
                    return super().post()
                x = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
                if "name" in x:
                    return self.send(test.begin(str(x["name"]), x.get("knows")))
                if "part" in x:
                    if pathlib.Path(it.store.path) != stores[x["part"]].resolve():
                        it.show(stores[x["part"]])
                    return self.send({"ok": True})
                self.send(test.answer(x["q"], x["what"]))
                if test.said["done"]:
                    done.set()
        page = None
        for p in (port or 8399, 0):
            try:
                page = server.Server(("127.0.0.1", p), Page)
                break
            except OSError:
                pass
        threading.Thread(target=page.serve_forever, daemon=True).start()
        address = f"http://127.0.0.1:{page.server_address[1]}/"
        print(f"The test is open at {address}\nLeave this window open until you are done. To stop, press Ctrl-C: the next start goes on where you were.", flush=True)
        if show:
            webbrowser.open(address)
        try:
            while not done.wait(.5):
                pass
            time.sleep(2)  # so that the page gets its last answer
            print(f"Done, thank you. Your answers are in {test.file}")
        except KeyboardInterrupt:
            print("Stopped. Start it again with the same name to go on.")
        page.shutdown()
        it.store.approved.stop()


if __name__ == "__main__":
    main(*[int(x) for x in sys.argv[1:] if x.isdigit()][:1], show="--no-browser" not in sys.argv)
