# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "tifffile", "imagecodecs", "pillow", "scipy", "scikit-image", "onnxruntime"]
# ///
"""Makes the public demo, a folder of plain files that any web host can serve: uv run shared/app/demo/build.py

It judges the images below with the real app and the real judge, then puts the app's page, its docs and the results together. demo.js
stands in for the tool. At the end it checks that nothing private is in there. Nothing is published. See README.md beside this file."""
import argparse, csv, getpass, gzip, hashlib, json, os, pathlib, re, shutil, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mask_inbox import SHARED, judging  # noqa: E402
from mask_inbox.judge.models import FOLDER  # noqa: E402
from mask_inbox.results import Runner, Store  # noqa: E402
from mask_inbox.server import App  # noqa: E402

REPO = SHARED.parent
FIRST, UNCLEAR = ("img_0004", "img_0147"), "img_0022"  # these arrive first: one that is accepted, then a clear question. And one left out, as it would open the list with a question that a newcomer cannot see
# What is in the demo. The lamella images are those of the app's own sample but one, here at full size. For the volumes: which of their masks came in (None:
# all of them). One volume came with a single mask, as a lab with one model has it. Nothing the judge said was changed.
PICKS = {
    "lamella": sorted((f.stem for f in (HERE.parent / "mask_inbox/sample/images").glob("*.tif") if f.stem != UNCLEAR), key=lambda id: (id not in FIRST, id)),
    "vesicle": {"CryoET010": None, "CryoET009": [1], "CryoET045": None},
    "placenta": {"WL001": None, "WL009": None},
}
DATA = {"lamella": "fibsem", "vesicle": "cryoet/CryoET_Synaptic_Vesicle", "placenta": "placenta/Hackathon"}
INTRO = "img_0084"  # the picture on the first page
# As registered with the three records (api.datacite.org, read 16 Dec 2026)
CREDITS = {
    "lamella": {"text": "Images and masks by Casper Berger and Michele Darrow,", "where": "Zenodo 24786597", "url": "https://doi.org/10.5281/zenodo.24786597", "licence": "CC BY 4.0", "terms": "https://creativecommons.org/licenses/by/4.0/"},
    "vesicle": {"text": "Images and masks by Calina Glynn, Rebecca Csondor, Jake Smith, Avery Pennington, Michael Grange, Matthew Case, Ana Katsini and Dolapo Adebo,", "where": "Zenodo 24830753", "url": "https://doi.org/10.5281/zenodo.24830753", "licence": "CC0 1.0", "terms": "https://creativecommons.org/publicdomain/zero/1.0/"},
    "placenta": {"text": "Images and masks by Dolapo Adebo, Sam Kersley, Avery Pennington and Michele Darrow,", "where": "Zenodo 24831145", "url": "https://doi.org/10.5281/zenodo.24831145", "licence": "CC0 1.0", "terms": "https://creativecommons.org/publicdomain/zero/1.0/"},
}


def folder(kind, work):
    """A folder that holds only our picks, as links, in the organisers' own layout. So the app's reader for it does the rest: dev images only, and never the mask a person corrected."""
    data, to, picks = REPO / "data" / DATA[kind], work / kind / "input", PICKS[kind]
    shutil.rmtree(to, ignore_errors=True)
    to.mkdir(parents=True)
    if kind == "lamella":
        with open(data / "data.csv", newline="") as f, open(to / "data.csv", "w", newline="") as out:
            rows = csv.DictReader(f)
            table = csv.DictWriter(out, rows.fieldnames)
            table.writeheader()
            table.writerows(r for r in rows if r["image_id"] in picks)
        for name in ("key.csv", "data"):
            (to / name).symlink_to((data / name).resolve())
    else:
        for part in ("image", "segmentations"):
            (to / part).mkdir()
            for f in sorted((data / part).iterdir()):
                id, _, number = f.stem.partition("_pred_")
                if id in picks and (not number or picks[id] is None or int(number) in picks[id]):
                    (to / part / f.name).symlink_to(f.resolve())
    return to


def judged(kind, work, judge):
    to = work / kind / "results"
    if (to / "run.json").exists() and set(Store(to).cases) - set(PICKS[kind]):
        shutil.rmtree(to)  # it holds images that were in the demo before, perhaps from another judge
    store = Store(to, create=True)
    runner = Runner(store, folder(kind, work), kind, judge, on_case=lambda c: print(f"  {c['id']}: {c['verdict']['balanced']}, {c['seconds']} s. {c['why']}", flush=True))
    runner.start().thread.join()
    ids = set(PICKS[kind])
    bad = [c["id"] for c in store.cases.values() if c["id"] in ids and c["status"] != "done"]
    assert store.run["status"] == "finished" and not bad and ids <= set(store.cases), f"{kind} was not judged: {store.run.get('error') or bad or ids - set(store.cases)}"
    return store.path


def colours(store, c):
    """(grey picture, best mask, its error map) of a flat case, as the page has them."""
    W, H = c["size"]
    grey = np.asarray(Image.open(store / f"cases/{c['file']}.webp").convert("L")).astype(float)
    packed = np.frombuffer(gzip.decompress((store / f"cases/{c['file']}.masks.gz").read_bytes()), "<u2").reshape(-1, H, W)[c["order"][0]]
    return np.repeat(grey[..., None], 3, 2), packed & 15, packed >> 10 > 0


def intro(store, c, to):
    """Three pictures for the first page: the image, the mask, and where it may be wrong, in the colours of style.css."""
    rgb, mask, wrong = colours(store, c)
    paint = np.array([[0, 0, 0], [245, 166, 35], [46, 158, 79], [229, 56, 59], [242, 210, 27]], float)
    H, W = mask.shape
    w, x = int(H * 1.2), (W - int(H * 1.2)) // 2
    look = {"image": rgb, "mask": np.where((mask > 0)[..., None], rgb * .55 + paint[mask] * .45, rgb), "error": np.where((wrong > 0)[..., None], np.array([232, 33, 39.]), rgb * .6)}
    for name, a in look.items():
        Image.fromarray(a.astype(np.uint8)).crop((x, 0, x + w, H)).resize((480, 400), Image.LANCZOS).save(to / f"{name}.webp", quality=70)


def site(out, results, picks=PICKS):
    """Put the demo together. results: {kind: results folder}. picks: which of their images, or None for all of them."""
    web = HERE.parent / "mask_inbox"
    for old in out.iterdir() if out.exists() else ():
        if old.name != ".vercel":  # the link to a project on the host stays
            shutil.rmtree(old) if old.is_dir() else old.unlink()
    shutil.copytree(web / "web", out, dirs_exist_ok=True)
    shutil.copytree(web / "docs", out / "docs")
    (out / "demo").mkdir()
    (out / "results/cases").mkdir(parents=True)
    page = (out / "index.html").read_text(encoding="utf-8")
    for there, with_ in (('<link rel="stylesheet" href="style.css">', '<link rel="stylesheet" href="style.css">\n<link rel="stylesheet" href="demo/demo.css">\n<meta name="description" content="Find the bad masks without the right answer. Try the tool on real microscope images, in the browser.">'),
                         ('<script src="app.js">', '<script src="demo/demo.js"></script>\n<script src="app.js">')):
        assert page.count(there) == 1, f"index.html changed: {there} is not in it once"
        page = page.replace(there, with_)
    (out / "index.html").write_text(page, encoding="utf-8")
    for f in ("demo.js", "demo.css"):
        shutil.copy(HERE / f, out / "demo" / f)
    counts, seen = {}, set()
    for kind, store in results.items():
        app = App(sample=False)
        app.show(store)
        state = app.state(0, "")
        cases = {c["id"]: c for c in state.pop("cases")}
        cases = [cases[id] for id in (picks[kind] if picks else cases)]  # they arrive in this order
        for c in cases:
            c.pop("said", None)
        state["run"].update(folder="", results="", notes=[], warning=None, error=None, serves=False, lab=None, approved=None)  # the approved masks are big files, and not in the demo
        counts[kind] = len(cases)
        for c in cases:
            assert c["file"] not in seen, f"two kinds have an image called {c['file']}"
            seen.add(c["file"])
            for ending, to in (("webp", "webp"), ("thumb.webp", "thumb.webp"), ("masks.gz", "masks.bin")):
                shutil.copy(store / f"cases/{c['file']}.{ending}", out / f"results/cases/{c['file']}.{to}")
        shutil.copy(store / f"cases/{cases[0]['file']}.thumb.webp", out / f"demo/{kind}.webp")
        lines = app.store.table("scores").splitlines(keepends=True)  # one line for each mask. No image here has a name with a line break in it
        ids = {c["id"] for c in cases}
        scored = "".join([lines[0], *(r for r in lines[1:] if next(csv.reader([r]))[0] in ids)])
        (out / f"demo/{kind}.json").write_text(json.dumps({"state": state, "cases": cases, "scores": scored, "credits": CREDITS}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for kind in results:
        f = out / f"demo/{kind}.json"
        data = {"counts": counts, **json.loads(f.read_text(encoding="utf-8"))}
        f.write_text(json.dumps({"build": hashlib.sha1(json.dumps(data["cases"]).encode()).hexdigest()[:12], **data}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    if "lamella" in results:
        cases = json.loads((out / "demo/lamella.json").read_text(encoding="utf-8"))["cases"]
        intro(results["lamella"], next((c for c in cases if c["id"] == INTRO), cases[0]), out / "demo")


def check(out, dev=frozenset(json.loads((SHARED / "splits/lamella_split.json").read_text())["dev"])):
    """Nothing private, none of the images kept for the final check, and no mask that a person corrected. Raises if there is."""
    every = [f for f in out.rglob("*") if ".vercel" not in f.relative_to(out).parts]
    texts = {f: f.read_text(encoding="utf-8") for f in every if f.suffix in (".html", ".js", ".css", ".json", ".md", ".txt", ".csv")}
    private = {"a path of this computer": re.escape(str(pathlib.Path.home())) + r"|/(?:Users|home|private/tmp|var/folders)/\w|[A-Z]:\\\\?Users", "the name of this account": rf"(?i)\b{re.escape(getpass.getuser())}\b", "an email address": r"(?!git@github\.com)\b[\w.+-]+@[\w-]+\.(?!example\b)[a-z]{2,}",
               "a secret": r"\b(?:sk-|ghp_|github_pat_|xox[bap]-|AKIA)[\w-]{10,}", "the record we may not use": "21804785"}
    names = "\n".join(str(f.relative_to(out)) for f in every)
    for f, text in [*texts.items(), ("a file name", names)]:
        for what, pattern in private.items():
            if m := re.search(pattern, text):
                raise SystemExit(f"NOT READY: {what} is in {f}: {text[max(0, m.start() - 40):m.end() + 40]!r}")
        if dev is not None and (bad := set(re.findall(r"img_\d{4}", text)) - dev):
            raise SystemExit(f"NOT READY: {', '.join(sorted(bad))} in {f} {'is' if len(bad) == 1 else 'are'} not among the dev images.")
    known = {".html", ".js", ".css", ".json", ".md", ".webp", ".bin", ".woff2", ".txt"}
    if odd := [str(f.relative_to(out)) for f in every if f.is_file() and f.suffix not in known or f.is_symlink()]:
        raise SystemExit(f"NOT READY: files that nobody expected: {odd}")
    data = {k: json.loads((out / f"demo/{k}.json").read_text(encoding="utf-8")) for k in PICKS if (out / f"demo/{k}.json").exists()}
    files = {f"{c['file']}.{e}" for d in data.values() for c in d["cases"] for e in ("webp", "thumb.webp", "masks.bin")}
    if files != {f.name for f in (out / "results/cases").iterdir()}:
        raise SystemExit("NOT READY: results/cases holds other files than the images of the demo.")
    for kind, d in data.items():
        for c in d["cases"]:
            for m in c["masks"]:
                if not re.fullmatch(r"model_[123]" if kind == "lamella" else r"pred_\w+", m["source"] or ""):
                    raise SystemExit(f"NOT READY: {c['id']} has a mask from {m['source']!r}, which is not one of the models.")
    return data


def check_corrected(data, out):
    """The same from the pixels: no mask in the demo is the one a person corrected. Only this check opens those, and it keeps nothing of them."""
    import tifffile
    at = REPO / "data/fibsem"
    who = {r["image_id"]: r for r in csv.DictReader(open(at / "key.csv", newline=""))}
    where = {r["image_id"]: r for r in csv.DictReader(open(at / "data.csv", newline=""))}
    for c in data.get("lamella", {"cases": []})["cases"]:
        slot = next(s for s in "ABCD" if who[c["id"]][s] == "proofread")
        W, H = c["size"]
        theirs = judging.shrink(np.atleast_3d(tifffile.imread(at / where[c["id"]][f"label_{slot}"])).transpose(2, 0, 1), 1, c["step"][0], "most")[0]
        ours = np.frombuffer(gzip.decompress((out / f"results/cases/{c['file']}.masks.bin").read_bytes()), "<u2").reshape(-1, H, W) & 15
        if any((m == theirs).all() for m in ours):
            raise SystemExit(f"NOT READY: a mask of {c['id']} is the same as the one a person corrected. Choose another image.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=pathlib.Path, default=REPO / "data/_work/demo-site", help="the folder to make. What is in it is replaced")
    ap.add_argument("--judge", default="built-in", metavar="FILE.py:FUNCTION", help="another judge than the one that comes with the tool")
    ap.add_argument("--work", type=pathlib.Path, default=REPO / "data/_work/demo", help="where the results are kept, so a second build only judges what changed")
    args = ap.parse_args()
    if args.out.exists() and not (args.out / "demo/demo.js").exists() and any(args.out.iterdir()):
        raise SystemExit(f"{args.out} holds something else. Choose another folder with --out.")
    if (models := args.work / "models").is_dir():  # for the volume with one mask. README.md says how to get them
        os.environ.setdefault(FOLDER, str(models))
    results = {}
    for kind in [k for k in PICKS if PICKS[k]]:
        print(f"Judging {kind}", flush=True)
        results[kind] = judged(kind, args.work, args.judge)
    site(args.out, results)
    data = check(args.out)
    check_corrected(data, args.out)
    size = lambda fs: sum(f.stat().st_size for f in fs) / 1e6
    every = [f for f in args.out.rglob("*") if f.is_file()]
    for kind, d in data.items():
        first = [args.out / x for x in ("index.html", "style.css", "app.js", "demo/demo.js", "demo/demo.css", f"demo/{kind}.json")] + list((args.out / "demo").glob("*.webp")) + [args.out / f"results/cases/{c['file']}.thumb.webp" for c in d["cases"]]
        print(f"{kind}: {len(d['cases'])} images, " + ", ".join(f"{sum(c['verdict']['balanced'] == v for c in d['cases'])} {v}" for v in ("accept", "review", "reject")) + f". First load {size(first):.1f} MB")
    print(f"All checks passed. {len(every)} files, {size(every):.0f} MB, in {args.out}\nLook at it: python3 -m http.server -d {args.out} 8344")


if __name__ == "__main__":
    main()
