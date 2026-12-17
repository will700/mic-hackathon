# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Makes the public version of this repository, the one that we hand in: uv run workspaces/yoel/public/build.py OUT

It takes the files in KEEP from the current commit (not from the working copy), puts those in files/ on top, makes the few changes below, and checks the result. It
stops if something in there leads to a file that is not, or is private. main stays as it is. OUT must be new or empty.

    --branch     then make the branch "submission" of it, on this computer only. The steps to publish it: README.md beside this file
    --offline    do not try the links to other websites"""
import argparse, ast, concurrent.futures, csv, fnmatch, io, json, os, pathlib, re, subprocess, sys, tarfile, tempfile, urllib.error, urllib.request

# ---- To fill in. Each is written here and nowhere else. (The name of the tool is taken from the app: shared/app/rename.py)
DEMO = "https://try-grounded.vercel.app"  # address of the browser demo
VIDEO = "https://www.youtube.com/watch?v=qPiZsD8Tyc8"  # of the video
SUMMARY = "https://drive.google.com/drive/folders/16wQhCWcLGzXOBj0T_FpxcrRwqZooLdZW"  # of the two pages
# ----

REPO = pathlib.Path(__file__).resolve().parents[3]
FILES = "workspaces/yoel/public/files/"  # only the public version has these. Where main has a file of that name, they replace it
KEEP = ["LICENSE", ".github/workflows/app.yml", "shared/app", "shared/interface", "shared/splits/lamella_split.json"]
LEAVE = ["shared/app/test_tour.py", "shared/app/loop/record.mjs", "shared/app/rename.py", "shared/app/logo.py"]  # ten minutes of measuring tips, the camera for our film, and two helpers that had one job
PLACES = {  # taken as they are, under another name
    "submission/vesicle_ranking.csv": "workspaces/will/submission-3d/vesicle_ranking_draft.csv",
    "submission/placenta_ranking.csv": "workspaces/will/submission-3d/placenta_ranking_draft.csv",
    "docs/methods-reviewed.md": "docs/methods-reviewed.md",  # the 40 methods we reviewed; the video points here (Will, 17 Dec)
    "docs/bibliography.bib": "docs/writeup/references.bib",  # bibliography exported with Valency MCP (17 Dec)
    "evidence/lamella_37.json": "shared/night2/out_holdout_locked.json",
    "evidence/retrain.md": "shared/night2/out_closed_loop_lamella_curve.md",
    "evidence/retrain_3_and_5.md": "shared/night2/out_closed_loop_lamella_curve_small.md",
    "evidence/retrain.py": "shared/night2/closed_loop_lamella_curve.py",
    "evidence/retrain_parts.py": "shared/night2/closed_loop_lamella.py",
    "evidence/guards.py": "shared/night2/guards.py",
    "evidence/other_models_lamella.md": "shared/night2/out_v6_own_models_lamella_partial.md",
    "evidence/other_models_vesicles.md": "shared/night2/out_v6_own_models_vesicle_partial.md",
}
CUT = {  # whole functions that only make sense beside our experiments
    "shared/app/test_app.py": ["originals", "same_as_original", "test_same_as_the_teams_judge"],
    "shared/app/judge_numbers.py": ["numbers"],
    "evidence/retrain_parts.py": ["make_patch_corrected_mask", "main"],
}
OTHERS = """In these tables, `given` refers to the challenge masks, and all other rows use masks from models we trained ourselves. Those subsets test one, two, or three models drawn at random (`rand3`), from one architecture (`fam3`), or from repeated seeds (`seeds3`), plus mixed pools such as `g2o1` with two given masks and one of ours. Rows labelled `v6` use the previous judge version, and `old` uses the version before that; we did not re-measure v7 on these masks. We omit our trained model masks because of file size, so these tables cannot be reproduced from this repository alone. Only rows with three or more masks apply to v7, because v7 never auto-accepts one or two masks. The bad-mask rate counts each image or volume sequence once, showing the 95% interval followed by the raw fraction in brackets."""

RETRAIN = '''Tests whether selecting lamella images with our single-mask checks improves retraining over random selection. See evidence/README.md for how to read the results.

In each of 5 folds, repeated 5 times, we train a small U-Net on 6 milling series, predict masks on unseen series, and score each single mask with judge v7 without ground truth. We select K worst masks from distinct scenes for K in 10, 15, and 20, replace them with proofread masks, continue training, and measure held-out pixel error. We compare this against selecting K random images, the first K images, the K worst images without scene diversity, and the truly worst K images.

    uv run evidence/retrain.py            runs the full experiment on a GPU and regenerates retrain.md
    uv run evidence/retrain.py --smoke    runs a 4-minute verification pass on a laptop with meaningless numbers

This script generated retrain.md on 17 December 2026. For retrain_3_and_5.md, budgets was set to [3, 5].'''
PARTS = '''Helper components for retrain.py, covering the U-Net architecture, training loop, and single-mask selection. Scoring uses judge v7's single-mask checks, which match the previous version used for the saved run.'''

# (files, what it says on main, what it says in public). A text that is not there any more does no harm: check() finds what is left.
NOTES = r"workspaces/|docs/notes/|docs/decisions|docs/reference|shared/night2|shared/overnight|shared/explorer|shared/bench|shared/compute|shared/test-queue"
CHANGES = [
    ("shared/interface/judgement.py", 'The format and the reasons are in\ndocs/notes/2026-12-15-product-system-design.md, "The interface".', 'The format is explained in\nshared/app/mask_inbox/docs/writing-a-judge.md.'),
    (".github/*", "# by hand only: gh workflow run app.yml --ref BRANCH. Why: shared/app/README.md, \"Windows and Linux\"", "# by hand only: gh workflow run app.yml"),
    ("shared/app/pyproject.toml", "Nothing is published, and no licence is chosen yet.", "Licence: MIT."),
    # the judges
    ("*/judge/v7/__init__.py", re.compile(r'^"""Judge v7: .*?How good it is: card\.json\.', re.S), '"""Judge v7, the judge of the tool. No neural network, and nothing is trained. How good it is: card.json.'),
    ("*/judge/v7/__init__.py", " (docs/decisions.md, 17 Dec)", ""),
    ("*/judge/v7/lamella.py", " From judge_v6.py: _several_lamella, _energy_v6 (checks.image_fit) and _few_lamella.\n", "\n"),
    ("*/judge/v7/lamella.py", "(Fred's rule)", "(a lamella is one slab)"),
    ("*/judge/v7/lamella.py", " over the masks of our dev images: LAMELLA_1M_STATS in judge_v6.py", " over the masks of our 132 development images"),
    ("*/judge/v7/volumes.py", " From judge_v6.py: _staple_active_loo (vote) and _several_deep.\n", "\n"),
    ("*/judge/v7/general.py", re.compile(r"described: _judge_general in .*?How good the one before was: \S+\n", re.S), "described. What is judged like tissue has no quality, and very big images are judged on a smaller copy (LARGE).\n"),
    ("*/judge/v7/general.py", " (workspaces/will/dayrun/e44)", ""),
    ("*/judge/v[57]/general.py", ", as Will asks for big volumes", ""),
    ("*/judge/v7/checks.py", re.compile(r"image_fit: workspaces/.*?does not know our notes\.\n", re.S), "\n"),
    ("*/judge/v7/checks.py", "has not. \nThe others", "has not.\nThe others"),
    ("*/judge/v7/checks.py", re.compile(r" \(EM-[34]\)"), ""),
    ("*/judge/v5/__init__.py", re.compile(r'^"""Judge v5, .*?best-results-by-deliverable\.md\.', re.S), '"""Judge v5, the judge of the tool until 16 Dec. Kept to compare with, and because v7 builds on it: the limits in numbers.json are the same. How good it is: card.json.'),
    ("*/judge/v5/__init__.py", "(Fred's rule)", "(a lamella is one slab)"),
    ("*/judge/v5/__init__.py", " (Fred's find)", ""),
    ("*/judge/v5/__init__.py", '  # made by shared/app/judge_numbers.py', ""),
    ("*/judge/v5/__init__.py", re.compile(r"# Objects that are never accepted\. .*?\nNEVER_ACCEPT", re.S), "# Objects that are never accepted, such as (\"vesicle\",). On vesicle masks from models it had not seen, 21 to 25% of what it accepted was bad, so a careful lab may want that\nNEVER_ACCEPT"),
    ("*/judge/v5/__init__.py", re.compile(r"1 is right\. shared/night2/judge_v7_zero_nn\.py\)"), "1 is right)"),
    ("*/judge/v5/general.py", re.compile(r" The work of Will's day-run Claude: .*?How good it is: \S+\n", re.S), "\n"),
    ("*/judge/v5/checks.py", re.compile(r" The work of Will and his overnight Claude:.*?test_app\.py compares the two\.", re.S), ""),
    ("*/judge/v[57]/card.json", re.compile(r'^ "(from|commit)": "[^"]*",\n', re.M), ""),
    # the tool
    ("*/mask_inbox/__init__.py", ' Formats: docs/notes/2026-12-15-product-system-design.md, "The interface".', " The format of a judge: shared/interface/judgement.py."),
    ("*/mask_inbox/__init__.py", 'To move: README.md, "Moving to another repository"', "To move it, change it in both"),
    ("*/mask_inbox/__init__.py", re.compile(r" To change them everywhere: shared/app/rename\.py[^\n]*"), ""),
    ("*/mask_inbox/models.py", re.compile(r"The idea and the method are Will's: .*?\n(?=A model counts)", re.S), ""),
    ("*/mask_inbox/models.py", re.compile(r", and what did not hold is not on the\npage: \S+"), ", and what did not hold is not on the page."),
    ("*/mask_inbox/judging.py", re.compile(r" Chosen in workspaces/\S+"), ""),
    ("*/mask_inbox/judging.py", re.compile(r" Tested: workspaces/\S+"), ""),
    ("*/mask_inbox/judging.py", re.compile(r" \(workspaces/\S+ workspaces/\S+ test 4\)"), ""),
    ("*/mask_inbox/judging.py", re.compile(r" Measured: workspaces/\S+ and shared/night2/\S+"), ""),
    ("*/mask_inbox/upnext.py", re.compile(r"\nMeasured in workspaces/.*?adaptive-triage\."), ""),
    ("*/mask_inbox/upnext.py", "(as in shared/splits)", "(as in shared/splits/lamella_split.json)"),
    ("*/mask_inbox/upnext.py", re.compile(r"  # as tested in workspaces/\S+"), ""),
    ("*/mask_inbox/upnext.py", re.compile(r"a simulated person: workspaces/\S+ Test 5\."), "a simulated person: docs/what-it-cannot-do.md."),
    ("*/mask_inbox/web/app.js", "// It began as a copy of workspaces/yoel/mockup/app. No framework", "// No framework"),
    ("*/mask_inbox/web/app.js", re.compile(r" Why: workspaces/\S+\.md"), ""),
    ("*/mask_inbox/web/style.css", "/* Tokens, components and layout of workspaces/yoel/mockup/app in one file. Rules: design-system.html there. */", "/* Tokens, components and layout in one file. */"),
    ("shared/app/make_sample.py", ' How the judge sees\nthem is in README.md, "The sample and the tour".', ""),
    ("shared/app/judge_numbers.py", 'needs the data (README.md at the top)', "needs the data (evidence/README.md)"),
    ("shared/app/judge_numbers.py", 'WILL = REPO / "workspaces/will"\n', ""),
    ("shared/app/judge_numbers.py", ": the lines of workspaces/will/dayrun/e22", ""),
    ("shared/app/test_app.py", "What the monkey found (workspaces/yoel/monkey)", "What clicking at random found"),
    ("shared/app/test_app.py", "The judge is a copy of Will's general one.", "The judge is general.py."),
    ("shared/app/test_flows_*.py", re.compile(r"(Walks the flows) .*? of workspaces/\S+ that matter most"), r"\1 that matter most"),
    ("shared/app/examples/README.md", re.compile(r"^_2026-12-16, Yoel with Claude\. Status: both (.*)_$", re.M), r"Both \1"),
    ("shared/app/demo/build.py", "PUBLIC = False", "PUBLIC = True"),
    ("shared/app/server/*", re.compile(r"\(workspaces/[^)]*\)"), ""),
    # the evidence
    ("evidence/guards.py", re.compile(r'^""".*?"""', re.S), '"""What our experiments share: the split of the lamella images, checks that no held-back image or milling series gets into a training set, and the 95% range from redrawing whole series."""'),
    ("evidence/guards.py", "parents[2]", "parents[1]"),
    ("evidence/retrain.py", re.compile(r'""".*?"""', re.S), f'"""{RETRAIN}"""'),
    ("evidence/retrain_parts.py", re.compile(r'""".*?"""\nfrom', re.S), f'"""{PARTS}"""\nfrom'),
    ("evidence/retrain*.py", "REPO = HERE.parents[1]", "REPO = HERE.parent"),
    ("evidence/retrain*.py", re.compile(r'sys\.path\.insert\(0, str\(REPO / "workspaces/[^\n]*\n'), ""),
    ("evidence/retrain.py", "import closed_loop_lamella as CL", "import retrain_parts as CL"),
    ("evidence/retrain.py", 'HERE / "out_closed_loop_lamella_curve.md"', 'HERE / "retrain.md"'),
    ("evidence/retrain.py", 'REPO / "data/_work/night2/closed_loop_lamella_curve"', 'REPO / "data/_work/retrain"'),
    ("evidence/retrain.py", "GPU Queue #2: Expanded Lamella Closed-Loop Learning Curve", "Retraining on chosen lamella images"),
    ("evidence/retrain_parts.py", re.compile(r"import judge_v6 as j6[^\n]*\n"), "from mask_inbox.judge.v7 import lamella  # noqa: E402\n"),
    ("evidence/retrain_parts.py", re.compile(r"from train3d import UNet[^\n]*\n"), ""),
    ("evidence/retrain_parts.py", "j6._few_lamella(img, [pred], use_models=False)", "lamella.few(img, [pred])"),
    ("evidence/retrain_parts.py", re.compile(r"\nOUT_DIR = .*?\n}\n", re.S), "\n"),
    ("evidence/retrain_parts.py", re.compile(r"import (argparse|copy|json|os|time)\n"), ""),
    ("evidence/retrain_parts.py", re.compile(r'\n\nif __name__ == "__main__":\n    main\(\)\n'), "\n"),
    ("evidence/retrain*.py", "score_stream_maskcheck_1m", "score_alone"),
    ("evidence/retrain_parts.py", re.compile(r'"""100% label-free MaskCheck[^\n]*"""'), '"""The score of the judge for one mask alone. No answer is used."""'),
    ("evidence/other_models_*.md", re.compile(r"^<!--.*?-->\n", re.S), ""),
    ("evidence/other_models_*.md", re.compile(r" Same lines as Will's E23.*$", re.M), ""),
    ("evidence/other_models_*.md", re.compile(r"^Bad, each image or volume sequence counted once.*$", re.M), OTHERS),
]
OURS = "https://github.com/will700/mic-hackathon"
TEXT = {".py", ".md", ".json", ".js", ".mjs", ".css", ".html", ".txt", ".csv", ".toml", ".yml", ".yaml", ".sh", ".env", ".service", ".nf", ".lock", ""}


def git(*args):
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, check=True).stdout


def commit():
    return git("rev-parse", "HEAD").decode().strip()


def kept(out):
    """The files of the current commit, where they go in the public version."""
    with tarfile.open(fileobj=io.BytesIO(git("archive", "HEAD", "--", *KEEP))) as t:
        t.extractall(out, filter="data")
    for f in LEAVE:
        (out / f).unlink(missing_ok=True)
    for to, f in PLACES.items():
        (out / to).parent.mkdir(parents=True, exist_ok=True); (out / to).write_bytes(git("show", f"HEAD:{f}"))
    own = git("ls-tree", "-r", "--name-only", "HEAD", "--", FILES).decode().split("\n")[:-1]
    assert own, f"{FILES} is not in the current commit yet. Commit first"
    for f in own:
        to = out / f.removeprefix(FILES); to.parent.mkdir(parents=True, exist_ok=True); to.write_bytes(git("show", f"HEAD:{f}"))
    net = git("show", "HEAD:workspaces/will/overnight/track1/train3d.py").decode()
    with open(out / "evidence/retrain_parts.py", "a", encoding="utf-8") as f:
        f.write("\n\n" + "\n\n\n".join(part(net, n) for n in ("Block", "UNet")) + "\n")


def part(text, name):
    """A whole function or class."""
    at = next(n for n in ast.parse(text).body if getattr(n, "name", None) == name)
    return "\n".join(text.split("\n")[at.lineno - 1:at.end_lineno])


def texts(out):
    return {f: f.read_text(encoding="utf-8") for f in sorted(out.rglob("*")) if f.is_file() and ".git" not in f.relative_to(out).parts and f.suffix in TEXT and not f.name.startswith(".DS")}


def named():
    """The command, and the name that people read."""
    return re.search(r'^NAME, SHOWN = "([^"]+)", "([^"]+)"', git("show", "HEAD:shared/app/mask_inbox/__init__.py").decode(), re.M).groups()


def change(out):
    command, shown = named()
    for f, text in texts(out).items():
        path, was = f.relative_to(out).as_posix(), text
        for name in CUT.get(path, []):
            text = text.replace(part(text, name) + "\n\n\n", "")
        for files, a, b in CHANGES:
            if fnmatch.fnmatch(path, files):
                text = a.sub(b, text) if isinstance(a, re.Pattern) else text.replace(a, b)
        for token, to in (("[NAME]", shown), ("[COMMAND]", command), ("[DEMO LINK]", DEMO), ("[VIDEO LINK]", VIDEO), ("[SUMMARY LINK]", SUMMARY), ("[LOG]", f"{OURS}/blob/{commit()}")):
            text = text.replace(token, to or token) if path.endswith("README.md") else text
        if text != was:
            f.write_bytes(text.encode())


# ---- what must not be in there, and what must not lead nowhere

PRIVATE = {"a folder of somebody's computer": r"(?<![\w}])/(?:Users|home)/\w+|[A-Z]:\\+Users\\+\w+|/private/tmp/\w|/var/folders/\w",
           "an e-mail address": r"(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}\b",
           "a key": r"\b(?:sk-[\w-]{12,}|ghp_\w{10,}|github_pat_\w{10,}|xox[abpr]-[\w-]{8,}|AKIA[A-Z0-9]{12,}|AIza[\w-]{30,}|hf_[A-Za-z0-9]{20,})|-----BEGIN [A-Z ]*PRIVATE KEY",
           "a link to our Slack": r"[\w-]+\.slack\.com|\bC0[A-Z0-9]{8,}\b", "our notes": NOTES, "the record that nobody may use": r"21804785(?!\), which holds the answers)", "the model files that the tool does not use": r"judge-weights|\.onnx\b"}
FINE = re.compile(r"/Users/someone|someone@example\.com|(?:me|password|you):?[\w]*@[\w.-]*lab[\w.-]*|\w+@lab\.example|HIDDEN@lab\.example|@localhost|git@github\.com|workspaces/someone|\|workspaces/|r\"workspaces/|tailscale\.com/docs/reference|\"the record we may not use\": \"21804785|/(?:Users|home)/\.\.\.")


def slug(title):
    return re.sub(r"[^\w\- ]", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", title).strip().lower()).replace(" ", "-")


def bare(text):
    """The code alone, without comments and the texts at the top of files and functions."""
    tree = ast.parse(text)
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant): n.body.pop(0)
    return ast.dump(tree)


def check(out, offline):
    wrong, every = [], [f for f in out.rglob("*") if f.is_file() and ".git" not in f.relative_to(out).parts]
    say = lambda f, text, at, what: wrong.append(f"{f.relative_to(out)}:{text.count(chr(10), 0, at) + 1}: {what}")
    there = lambda p: any(out.glob(p)) if "*" in p else (out / p).exists()
    body, links = texts(out), {}
    for f in every:  # pictures and the like too: a name can be in what a program wrote into them
        text = body.get(f) or f.read_bytes().decode("latin-1")
        text = re.sub(re.escape(OURS) + r"/blob/[0-9a-f]{40}/[\w./-]*", lambda m: "-" * len(m[0]), text)  # these are tried below
        for what, pattern in PRIVATE.items():
            if f not in body and what in ("an e-mail address", "our notes"): continue
            for m in re.finditer(pattern, text):
                if not FINE.search(text[max(0, m.start() - 32):m.end() + 12]): say(f, text, m.start(), f"{what}: {m[0]}")
        if f.is_symlink(): wrong.append(f"{f.relative_to(out)}: a link to {f.readlink()}")
    for f, text in body.items():
        for m in re.finditer(r"(?<![\w/.~-])((?:shared|evidence|submission)/[\w*./-]*[\w*/])", text):  # a path in words or code
            if not there(m[1]) and not there(m[1].rstrip("/")): say(f, text, m.start(), f"{m[1]} is not here")
        for m in re.finditer(re.escape(OURS) + r"/(?:tree|blob)/([\w.-]+)(?:/([\w./-]*\w))?", text):
            if m[1] == "submission":  # this tree
                if m[2] and not there(m[2]): say(f, text, m.start(), f"{m[2]} is not here")
            elif m[1] not in ("main", commit()): say(f, text, m.start(), f"a link to {m[1]}")
            elif m[2] and subprocess.run(["git", "cat-file", "-e", f"HEAD:{m[2]}"], cwd=REPO, capture_output=True).returncode: say(f, text, m.start(), f"{m[2]} is not on main")
        for m in re.finditer(rf"\b(?:uvx|uv tool (?:install|run)|pip3? install|pipx (?:install|run))(?: --?\w[\w-]*(?: \w+)?)*? {named()[0]}\b", text):  # on PyPI this name is a package of somebody else
            say(f, text, m.start(), f"installs a package from PyPI that is not ours: {m[0]}")
        if f.suffix != ".md": continue
        words = re.sub(r"^```.*?^```", lambda m: "\n" * m[0].count("\n"), text, flags=re.M | re.S)
        for m in re.finditer(r"""\]\(([^)\s]+)\)|<(https?://[^>\s]+)>|\b(?:src|srcset|href)="([^"]+)\"""", words):
            to = m[1] or m[2] or m[3]
            if to.startswith("http"):
                links.setdefault(to.split("#")[0], (f, text, m.start())); continue
            path, _, anchor = to.partition("#"); goal = (f.parent / path).resolve() if path else f
            if not goal.exists() or not goal.is_relative_to(out.resolve()): say(f, words, m.start(), f"the link {to} leads nowhere")
            elif anchor and goal.suffix == ".md" and anchor not in {slug(t) for t in re.findall(r"^#+ (.+)$", goal.read_text(encoding="utf-8"), re.M)}: say(f, words, m.start(), f"{to}: no such heading")
    for f in (out / "shared/app/mask_inbox").rglob("*.py"):  # only words may have changed, so the tool gives the same results
        if bare(body[f]) != bare(git("show", f"HEAD:{f.relative_to(out)}").decode()): wrong.append(f"{f.relative_to(out)}: its code is not the same as on main")
    split = json.loads((out / "shared/splits/lamella_split.json").read_text())
    wrong += [f"{f.relative_to(out)}: one of the 37 images that were kept back" for f in every if f.suffix != ".py" and f.stem in split["holdout"]]
    for kind, volumes, masks in (("vesicle", 47, 8), ("placenta", 20, 10)):
        rows = list(csv.reader((out / f"submission/{kind}_ranking.csv").read_text().splitlines())); ids = [r[0].split("_pred_")[0] for r in rows[1:]]
        if rows[0] != ["file"] or len({r[0] for r in rows[1:]}) != volumes * masks or sum(a != b for a, b in zip(ids, ids[1:])) != volumes - 1 or {ids.count(i) for i in ids} != {masks}:
            wrong.append(f"submission/{kind}_ranking.csv: not {volumes} volumes of {masks} masks each")
    if "| CryoET008 |" not in body[out / "evidence/volumes.md"]:
        wrong.append("evidence/volumes.md is empty. Run evidence/volumes.py in OUT with the data, and save what it prints as files/evidence/volumes.md")
    sure, unsure = [], []
    def visit(url):
        try:
            urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (link check)"}), timeout=20).close()
        except urllib.error.HTTPError as e:
            (sure if e.code in (404, 410) else unsure).append((url, e.code))
        except Exception as e:
            (sure if "nodename" in str(e) or "not known" in str(e) else unsure).append((url, e))
    if not offline:
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            list(pool.map(visit, [u for u in links if not u.startswith(OURS)]))  # ours opens once the repository is public
    for url, e in sure: say(*links[url], f"dead link ({e}): {url}")
    for url, e in unsure: print(f"Could not try this link, open it by hand ({e}): {url}")
    if wrong:
        raise SystemExit("NOT READY:\n  " + "\n  ".join(sorted(set(wrong))))
    return every


def branch(out):
    """A commit that holds OUT and nothing else, on top of the commit of main that it was built from and of the last version of the branch. So the history stays, and nobody has to force a push."""
    git("fetch", "-q", "origin")
    if subprocess.run(["git", "merge-base", "--is-ancestor", "HEAD", "origin/main"], cwd=REPO).returncode:
        raise SystemExit("The current commit is not on origin/main. Push it first, as the README links to it.")
    with tempfile.TemporaryDirectory() as d:
        env = {**os.environ, "GIT_INDEX_FILE": f"{d}/index", "GIT_WORK_TREE": str(out), "GIT_DIR": git("rev-parse", "--absolute-git-dir").decode().strip()}
        subprocess.run(["git", "add", "-A", "-f", "."], cwd=out, env=env, check=True)
        tree = subprocess.run(["git", "write-tree"], cwd=out, env=env, check=True, capture_output=True, text=True).stdout.strip()
    old = subprocess.run(["git", "rev-parse", "-q", "--verify", "origin/submission"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    if old and git("rev-parse", f"{old}^{{tree}}").decode().strip() == tree:
        return print("origin/submission holds exactly this already.")
    made = git("commit-tree", tree, *(["-p", old] if old else []), "-p", commit(), "-m", f"The version we hand in, built from {commit()[:8]} of main by workspaces/yoel/public/build.py\n\nEverything we did is on the branch main.").decode().strip()
    git("update-ref", "refs/heads/submission", made)
    print(f"The branch submission is {made[:8]}, on this computer only. To publish it: git push origin submission")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("out", type=pathlib.Path); p.add_argument("--offline", action="store_true"); p.add_argument("--branch", action="store_true"); a = p.parse_args()
    if a.out.exists() and any(a.out.iterdir()):
        raise SystemExit(f"{a.out} is not empty. Name a new folder.")
    a.out.mkdir(parents=True, exist_ok=True); out = a.out.resolve()
    if git("status", "--porcelain").strip(): print("Some changes here are not committed, so they are not in it.")
    kept(out); change(out); every = check(out, a.offline)
    print(f"{out}: {len(every)} files, {sum(f.stat().st_size for f in every) / 1e6:.1f} MB, from {git('log', '-1', '--format=%h %s').decode().strip()}")
    if open_ := sorted({t for f in every if f.suffix == ".md" for t in re.findall(r"\[(?:DEMO|VIDEO|SUMMARY) LINK\]", f.read_text(encoding="utf-8"))}):
        print("\n" + "=" * 72 + f"\nWARNING — DO NOT SUBMIT YET! STILL TO FILL IN (lines 15-17 of build.py):\n  {', '.join(open_)}\n" + "=" * 72 + "\n")
    if a.branch: branch(out)


if __name__ == "__main__":
    main()
