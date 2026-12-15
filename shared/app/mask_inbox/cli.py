"""Open a folder of images and masks, judge each one, and answer the few questions the tool has.

    maskcheck                                     opens the inbox in your browser
    maskcheck demo                                the same, on sample images, with a short tour
    maskcheck run FOLDER --object lamella         judges a folder without a page
    maskcheck run FOLDER --object lamella --watch keeps judging new images as they land
    maskcheck view RESULTS                        opens the inbox on a run you already have

In the repository, "uv run shared/app/run.py" does the same as "maskcheck".
"""
import argparse, pathlib, signal, sys, threading, time, webbrowser
from . import NAME, OBJECTS, Problem


def browse(address):
    try:
        opened = webbrowser.open(address)
    except Exception:  # whatever is wrong with the browser, the page itself is there
        opened = False
    if not opened:
        print(f"Your browser did not open. Copy this address into it: {address}", flush=True)


def page(app, args):
    from .server import serve
    server = serve(app, args.port)
    address = f"http://127.0.0.1:{server.server_address[1]}/{'sample/' if args.do == 'demo' else ''}"
    print(f"The inbox is open at {address}\nLeave this window open while you work. Press Ctrl-C to stop.", flush=True)
    if not args.no_browser:
        threading.Timer(.3, browse, [address]).start()
    for name in ("SIGTERM", "SIGHUP"):  # the terminal was closed: stop as cleanly as with Ctrl-C
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), signal.default_int_handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    app.close()
    print("\nStopped. Everything you decided is saved.")


def run(args):
    from . import readers
    from .results import Runner, Store
    folder = pathlib.Path(args.folder).expanduser().resolve()
    readers.scan(folder, empty=args.watch)  # before anything is written
    store = Store(args.results or folder / "results", create=True)
    if args.mode and args.mode != store.mode():
        store.say([{"kind": "mode", "mode": args.mode}])

    def line(c):
        where = "could not be judged" if c["status"] == "failed" else {"accept": "accept", "review": "needs a person", "reject": "send back"}[store.decision(c, store.said().get(c["id"], {}), store.mode())[0]]
        print(f"[{len(store.judged())}/{len(store.cases)}] {c['id']}: {where}. {c['why']} ({c['seconds']} s)", flush=True)

    runner = Runner(store, folder, args.object, args.judge, args.workers, args.watch, line)
    if runner.judge["placeholder"]:
        print("PLACEHOLDER SCORES. They are invented, so do not use them. When a judge is real, its file says: " + f"{runner.judge['name']}.placeholder = False")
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
    n, status = store.count(), store.run["status"]
    broken = f" ({n['broken']} of them could not be read or judged in full)" if n["broken"] else ""
    print(f"{n['accept']} accepted, {n['review']} need a person{broken}, {n['reject']} sent back.")
    print(f"Results: {store.path}")
    if status == "failed":
        print(f"The run stopped. {store.run['error']}", file=sys.stderr)
        return 1
    if status == "paused":
        print("Stopped. Run the same command to continue.")
        return 130
    return 1 if n["broken"] else 0


def main():
    both = argparse.ArgumentParser(add_help=False)
    both.add_argument("--judge", default=argparse.SUPPRESS, metavar="FILE.py:FUNCTION", help="the judge to use instead of the placeholder")
    both.add_argument("--workers", type=int, default=argparse.SUPPRESS, help="cases judged at the same time (default: up to 4). Big volumes always run one by one")
    web = argparse.ArgumentParser(add_help=False)
    web.add_argument("--port", type=int, default=argparse.SUPPRESS, help="the number at the end of the page's address")
    web.add_argument("--no-browser", action="store_true", default=argparse.SUPPRESS, help="do not open the browser")
    ap = argparse.ArgumentParser(prog=NAME, description=__doc__.split("\n\n")[0], parents=[both, web])
    ap.add_argument("--results", default=argparse.SUPPRESS, help="where results go (default: a folder called results inside the folder you open)")
    sub = ap.add_subparsers(dest="do")
    r = sub.add_parser("run", parents=[both], help="judge a folder without opening a page")
    r.add_argument("folder")
    r.add_argument("--object", required=True, choices=list(OBJECTS), help="what is in the images")
    r.add_argument("--results", default=argparse.SUPPRESS, help="where results go (default: FOLDER/results)")
    r.add_argument("--mode", choices=["cautious", "balanced", "lenient"], help="how often it asks a person")
    r.add_argument("--watch", action="store_true", help="keep going and judge new images as they land")
    sub.add_parser("demo", parents=[web], help="open the inbox on sample images that come with the tool, with a short tour")
    v = sub.add_parser("view", parents=[both, web], help="open the inbox on results you already have")
    v.add_argument("folder", metavar="RESULTS")
    # Not set_defaults: the parsers share these options, and one after the command would reset one given before it
    args = argparse.Namespace(**{"judge": "placeholder", "workers": None, "port": None, "no_browser": False, "results": None, **vars(ap.parse_args())})
    try:
        if args.workers is not None and args.workers < 1:
            raise Problem("--workers must be 1 or more.")
        if args.do == "run":
            return run(args)
        from .server import App
        from .judging import load_judge
        load_judge(args.judge)  # says at once if it is no good
        app = App(args.judge, args.workers, args.results)
        if args.do == "view":
            app.show(args.folder)
        if args.do == "demo":
            app.try_sample()
        return page(app, args)
    except Problem as e:
        print(e, *["Add --results and a folder you may write in."] if args.do == "run" and "another place" in str(e) else [], file=sys.stderr)
        return 1

