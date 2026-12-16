"""Open a folder of images and masks, judge each one, and answer the few questions the tool has.

    maskcheck                                     opens the inbox in your browser
    maskcheck demo                                the same, on sample images
    maskcheck run FOLDER --object lamella         judges a folder without a page
    maskcheck run FOLDER --object lamella --watch keeps judging new images as they land
    maskcheck view RESULTS                        opens the inbox on a run you already have
    maskcheck serve FOLDER --object lamella       for a lab: the inbox, a watched folder, and cases by web call
    maskcheck check-judge FILE.py:FUNCTION        tells you whether a judge of your own fits
    maskcheck check-folder FOLDER --object lamella   tells you whether every image found its masks. --picture shows the classes
    maskcheck sample FOLDER                       copies the sample images to a new folder, to try things on
    maskcheck docs [PAGE]                         the docs as plain text, for a terminal or a coding agent
    maskcheck skill FOLDER                        teaches a coding agent to set this tool up, for example in ~/.claude/skills

In the repository, "uv run shared/app/run.py" does the same as "maskcheck".
"""
import argparse, os, pathlib, re, shutil, signal, sys, threading, time, webbrowser
from . import HERE, NAME, OBJECTS, PASSWORD, Problem, docs, say_utf8


def browse(address):
    try:
        opened = webbrowser.open(address)
    except Exception:  # whatever is wrong with the browser, the page itself is there
        opened = False
    if not opened:
        print(f"Your browser did not open. Copy this address into it: {address}", flush=True)


def page(app, args):
    from .server import serve
    try:
        server = serve(app, args.port)
    except Problem:
        app.close()
        raise
    address = f"http://127.0.0.1:{server.server_address[1]}/{'sample/' if args.do == 'demo' else ''}"
    print(f"The inbox is open at {address}\nLeave this window open while you work. Press Ctrl-C to stop.", flush=True)
    if app.door:
        print(f"Cases come in at {address}cases, and in the folder {app.door.folder}.", flush=True)
    if app.outbox and app.outbox.to:
        print(f"Decisions go to {app.outbox.to}.", flush=True)
    if not args.no_browser:
        threading.Timer(.3, browse, [address]).start()
    for name in ("SIGTERM", "SIGHUP", "SIGBREAK"):  # the terminal was closed: stop as cleanly as with Ctrl-C
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), signal.default_int_handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    app.close()
    print("\nStopped. Nothing from the sample is kept." if args.do == "demo" else "\nStopped. Everything you decided is saved.")


def placeholder_note(judge):
    if judge["placeholder"]:
        print(f"PLACEHOLDER SCORES. Do not use them: this judge does not say that it is real. When it is, its file says: {judge['name']}.placeholder = False", flush=True)


def lasts(folder):
    """In a container: does this folder come from outside? What is written anywhere else is gone with the container."""
    try:
        mounts = [pathlib.Path(line.split()[4]) for line in pathlib.Path("/proc/self/mountinfo").read_text(encoding="utf-8", errors="replace").splitlines()]
    except OSError:
        return True
    here = pathlib.Path(folder).resolve()
    return any(m != pathlib.Path("/") and (m == here or m in here.parents) for m in mounts)


def serve_lab(app, args):
    from .server import listen
    if os.environ.get(f"{NAME.upper()}_HOST") and not all(map(lasts, filter(None, (args.folder, args.results)))):  # only a container sets this
        raise Problem(f"Not started, as everything would be lost: {args.folder} is inside the container, and goes when the container goes. Give it a folder of this computer: docker run -v \"$PWD/data:{args.folder}\" ...")
    password, second = os.environ.pop(PASSWORD, "").strip(), None  # popped, so a judge does not see it
    if args.listen:
        if not password:
            raise Problem(f"--listen needs a password. Put one in the environment variable {PASSWORD}.")
        second = app.second = listen(app, args.listen, password)
        app.by_command = True
    try:  # a Mac allows 256 open files, which a busy lab can use up
        import resource
        soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
        resource.setrlimit(resource.RLIMIT_NOFILE, (max(soft, 4096 if hard == resource.RLIM_INFINITY else min(hard, 4096)), hard))
    except (ImportError, ValueError, OSError):  # Windows
        pass
    app.serve(args.folder, args.object, args.mode, args.notify)
    placeholder_note(app.runner.judge)
    if second:
        threading.Thread(target=second.serve_forever, daemon=True).start()
        print(f"Other computers send cases to port {second.server_address[1]} of this one, at /cases, with the password.", flush=True)
    elif app.way_in:
        print(f"Other computers can send images too, to port {app.way_in['port']} of this one, with the key. It was turned on at the page, and can be turned off there.{' Not yet: ' + app.shut if app.shut else ''}", flush=True)
    return page(app, args)


def copy_sample(args):
    """Something to try the commands on, for people who have no folder ready."""
    to = pathlib.Path(args.folder).expanduser()
    try:
        shutil.copytree(HERE / "sample", to, copy_function=shutil.copyfile)
    except FileExistsError:
        if (to / "CREDITS.txt").is_file():
            print(f"The sample is in {to} already.")
            return 0
        raise Problem(f"{to} is already there. Choose a name for a new folder.")
    except (OSError, shutil.Error) as e:
        raise Problem(f"The sample could not be saved in {to}. {getattr(e, 'strerror', None) or e.args[0][0][2]}")  # shutil.Error has a list: from, to and why
    print(f"20 lamella images with masks are in {to}. Where they come from: {to / 'CREDITS.txt'}")
    return 0


def check_judge(args):
    """Calls a judge on something small and checks what it returns. A crash is shown in full, which a run does not do."""
    import numpy as np
    from . import readers
    from .judging import check, load_judge
    judge, about = load_judge(args.judge_file)
    if args.object == "lamella":
        case, classes = readers.scan(HERE / "sample")["cases"][0], OBJECTS["lamella"]["classes"]
        image, spacing = readers.image(case["image"])
        masks = [readers.mask(path, source, image.shape, classes) for source, path in case["masks"]]
    else:  # a small made-up volume: a grey ball in noise, and three masks of it that are not the same size
        far, spacing = np.sqrt(sum(np.square(a - n / 2) for a, n in zip(np.ogrid[:24, :64, :64], (24, 64, 64)))), None
        image = (np.random.default_rng(0).normal(90, 10, far.shape) + 60 * (far < 10)).astype(np.uint8)
        masks = [(far < r).astype(np.uint8) for r in (9, 10, 11)]
    for some in (masks, masks[:1]):
        began = time.monotonic()
        said = judge(image.copy(), [m.copy() for m in some], args.object, spacing)
        try:
            check(said, some)
        except Exception as e:
            raise Problem(f"With {len(some)} mask{'s' * (len(some) > 1)}: {'the judge returned nothing' if said is None else e}.")
        print(f"With {len(some)} mask{'s' * (len(some) > 1)}: ok ({time.monotonic() - began:.1f} s). Balanced mode: {said['verdict']['balanced']}. {said['why']}")
    print(f"{about['name']} fits. " + ("Its scores count as placeholders, until its file says: " + f"{about['name']}.placeholder = False" if about["placeholder"] else "Its scores count as real."))
    return 0


def run(args):
    from . import readers
    from .results import Runner, Store
    folder = pathlib.Path(args.folder).expanduser().resolve()
    readers.scan(folder, empty=args.watch)  # before anything is written
    store = Store(args.results or folder / "results", create=True)
    if args.mode and args.mode != store.mode():
        store.say([{"kind": "mode", "mode": args.mode}])

    def line(c):
        where = "could not be judged" if c["status"] == "failed" else {"accept": "accept", "review": "needs a person", "reject": "send back"}[store.decision(c, store.said(c["id"]).get(c["id"], {}), store.mode())[0]]
        print(f"[{len(store.judged())}/{len(store.cases)}] {c['id']}: {where}. {'' if where == 'accept' else ' '.join(filter(None, [c['why'], c.get('error')])) + ' '}({c['seconds']} s)", flush=True)

    print("Reading the files.", flush=True)
    runner = Runner(store, folder, args.object, args.judge, args.workers, args.watch, line)
    placeholder_note(runner.judge)
    for note in store.run["notes"]:
        print(note)
    before = len(store.judged())
    if before:
        print(f"{before} of {len(store.cases)} cases were already judged.")
    runner.start()
    try:
        told = None
        while runner.alive():  # not thread.join: in Python 3.12 a Ctrl-C during it makes the thread look finished
            time.sleep(.1)
            if store.run["status"] == "running" and time.time() - store.moved > 60 and told != store.moved:
                told = store.moved
                print(f"No news for a minute. Still on {', '.join(c['id'] for c in list(store.cases.values()) if c['status'] == 'running') or 'the last case'}.", flush=True)
    except KeyboardInterrupt:
        runner.stop()
    store.approved.settle(look=True)
    n, status = store.count(), store.run["status"]
    broken = f" ({n['broken']} of them could not be read or judged in full)" if n["broken"] else ""
    print(f"{n['accept']} accepted, {n['review']} need a person{broken}, {n['reject']} sent back.")
    if n["accept"] and store.run.get("other_models"):
        print("The limits for accepting were set on other models' masks. Look through some of the accepted images first.")
    print(f"Approved masks: {store.approved.folder}")
    if store.approved.trouble:
        print(store.approved.trouble)
    print(f"Results: {store.path}")
    if status == "failed":
        print(f"The run stopped. {store.run['error']}", file=sys.stderr)
        return 1
    if status == "paused":
        print("Stopped. Run the same command to continue.")
        return 130
    return 1 if n["broken"] else 0


def with_env(ap, sub):
    """The command line, with each option that is not there taken from the environment: --no-browser is MASKCHECK_NO_BROWSER. The command
    line wins. Put in as if typed, so a wrong value is refused in the same words."""
    argv = sys.argv[1:]
    at = next((i for i, a in enumerate(argv) if a in sub.choices), None)
    more = []
    for action in (ap if at is None else sub.choices[argv[at]])._actions:
        option = action.option_strings[-1] if action.option_strings else "--help"
        value = os.environ.get(f"{NAME}_{option[2:]}".upper().replace("-", "_"), "").strip()
        if option != "--help" and value and not any(a.split("=")[0] == option for a in argv):
            more += [f"{option}={value}"] if action.nargs != 0 else [option] if value.lower() in ("1", "true", "yes") else []
    os.environ.pop(f"{NAME.upper()}_NOTIFY", None)  # it can hold a secret, and a judge sees the environment
    return argv + more if at is None else [*argv[:at + 1], *more, *argv[at + 1:]]


def show_docs(args):
    pages = {f.stem: f for f in sorted((HERE / "docs").glob("*.md"))}
    if args.page and args.page not in pages:
        raise Problem(f"There is no page called {args.page}. Choose one of {', '.join(pages)}.")
    print(pages[args.page].read_text(encoding="utf-8") if args.page else docs(f"{HERE / 'docs'}{os.sep}"))
    return 0


def skill():
    """SKILL.md, as https://agentskills.io wants it. Its jobs are the prompts of the page coding-agent.md, so there is one text to keep up to date."""
    text = (HERE / "docs/coding-agent.md").read_text(encoding="utf-8")
    jobs = re.findall(r"^## ([^\n]+)\n\n([^\n]+)\n\n```prompt\n(.*?)```$", text, re.M | re.S)
    return f"""---
name: {NAME}
description: Sets up and uses {NAME}, the tool that says which segmentation masks of microscope images cannot be trusted, without the right answer. Use it when somebody wants to check, rank or review masks of lamellae, vesicles or placenta tissue, to arrange images and masks in the folders, file names, file types and class numbers that {NAME} needs, to connect a segmentation pipeline to it, or to run it on a lab computer.
compatibility: Needs a terminal and uv. Reads the docs of {NAME} from the installed tool.
---

# {NAME}

Find the job that fits what the person wants, and do that one. If none fits, ask. In each job, "I", "me" and "my" are the person you work for.

{chr(10).join(f"- **{name}.** {when}" for name, when, _ in jobs)}

{(chr(10) * 2).join(f"## {name}{chr(10) * 2}{job.strip()}" for name, _, job in jobs)}
"""


def write_skill(args):
    to = pathlib.Path(args.folder).expanduser() / NAME / "SKILL.md"
    try:
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_text(skill(), encoding="utf-8")
    except OSError as e:
        raise Problem(f"The skill could not be saved as {to}. {e.strerror or e}.")
    print(f"The skill is in {to}. Start your agent again, and ask it to set up {NAME}.")
    return 0


def main():
    say_utf8()
    both = argparse.ArgumentParser(add_help=False)
    both.add_argument("--judge", default=argparse.SUPPRESS, metavar="FILE.py:FUNCTION", help="a judge of your own, to use instead of the one that comes with the tool")
    both.add_argument("--workers", type=int, default=argparse.SUPPRESS, help="cases judged at the same time (default: up to 4). Big volumes always run one by one")
    web = argparse.ArgumentParser(add_help=False)
    web.add_argument("--port", type=int, default=argparse.SUPPRESS, help="the number at the end of the page's address")
    web.add_argument("--no-browser", action="store_true", default=argparse.SUPPRESS, help="do not open the browser")
    ap = argparse.ArgumentParser(prog=NAME, description=__doc__.split("\n\n")[0], parents=[both, web])
    ap.add_argument("--results", default=argparse.SUPPRESS, help="where results go (default: a folder called results inside the folder you open)")
    sub = ap.add_subparsers(dest="do")
    work = argparse.ArgumentParser(add_help=False)
    work.add_argument("folder")
    work.add_argument("--object", required=True, choices=list(OBJECTS), help="what is in the images")
    work.add_argument("--results", default=argparse.SUPPRESS, help="where results go (default: FOLDER/results)")
    work.add_argument("--mode", choices=["cautious", "balanced", "lenient"], help="how often it asks a person")
    r = sub.add_parser("run", parents=[both, work], help="judge a folder without opening a page")
    r.add_argument("--watch", action="store_true", help="keep going and judge new images as they land")
    s = sub.add_parser("serve", parents=[both, web, work], help="for a lab: the inbox, a watched folder, and cases by web call")
    s.add_argument("--notify", metavar="URL", help="your own address, which is told each decision")
    s.add_argument("--listen", metavar="HOST:PORT", help=f"a second address that takes cases from other computers. Needs a password in {PASSWORD}")
    sub.add_parser("demo", parents=[web], help="open the inbox on sample images that come with the tool")
    c = sub.add_parser("check-judge", help="check that a judge of your own returns what the tool needs")
    c.add_argument("judge_file", metavar="FILE.py:FUNCTION")
    c.add_argument("--object", default="lamella", choices=list(OBJECTS), help="what to call it on: the sample image for lamella (the default), or a small made-up volume")
    f = sub.add_parser("check-folder", help="before a run: did every image find its masks, and what do the class numbers mean?")
    f.add_argument("folder")
    f.add_argument("--object", required=True, choices=list(OBJECTS), help="what is in the images")
    f.add_argument("--picture", metavar="FILE.png", help="save a picture of some images with each class in a colour, to look at")
    sub.add_parser("skill", help="save the skill for coding agents in a folder, for example ~/.claude/skills").add_argument("folder")
    sub.add_parser("sample", help="copy the sample images to a new folder, to try things on").add_argument("folder")
    sub.add_parser("docs", help="the docs as plain text. Without a name: the list of pages").add_argument("page", nargs="?")
    v = sub.add_parser("view", parents=[both, web], help="open the inbox on results you already have")
    v.add_argument("folder", metavar="RESULTS")
    if len(sys.argv) == 2 and sys.argv[1] not in sub.choices and pathlib.Path(sys.argv[1]).expanduser().is_dir():  # a natural first try
        print(f"To judge this folder: {NAME} run '{sys.argv[1]}' --object {'|'.join(OBJECTS)}\nOr start {NAME} on its own, and choose the folder on the page.", file=sys.stderr)
        return 2
    # Not set_defaults: the parsers share these options, and one after the command would reset one given before it
    args = argparse.Namespace(**{"judge": "built-in", "workers": None, "port": None, "no_browser": False, "results": None, **vars(ap.parse_args(with_env(ap, sub)))})
    try:
        if args.workers is not None and args.workers < 1:
            raise Problem("--workers must be 1 or more.")
        if args.do == "run":
            return run(args)
        if args.do == "sample":
            return copy_sample(args)
        if args.do == "check-folder":
            from .look import check
            return 0 if check(args.folder, args.object, args.picture) else 1
        if args.do == "skill":
            return write_skill(args)
        if args.do == "docs":
            return show_docs(args)
        if args.do == "check-judge":
            return check_judge(args)
        from .server import App
        from .judging import load_judge
        load_judge(args.judge)  # says at once if it is no good
        app = App(args.judge, args.workers, args.results)
        if args.do == "serve":
            return serve_lab(app, args)
        if args.do == "view":
            app.show(args.folder)
        if args.do == "demo":
            app.try_sample()
        return page(app, args)
    except Problem as e:
        print(e, *["Add --results and a folder you may write in."] if args.do in ("run", "serve") and "another place" in str(e) else [], file=sys.stderr)
        return 1
    except KeyboardInterrupt:  # before there was anything to stop
        return 130

