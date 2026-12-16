"""Makes README.md, the table of every text, from screens.json and screens-after.json (capture.py), terminal.json and the lists of changes: python3 workspaces/yoel/words/make.py"""
import ast, json, pathlib, re, subprocess, sys
from norm import norm, words
HERE = pathlib.Path(__file__).resolve().parent; APP = HERE.parents[2] / "shared/app/mask_inbox"


def changes(name):
    some = {}
    for line in (HERE / name).read_text().splitlines():
        if line and not line.startswith("#"):
            old, arrow, new = line.partition(" =>"); some[old] = new.strip() if arrow else None
    return some


CUTS, screens, real = changes("cuts.txt"), json.loads((HERE / "screens.json").read_text()), json.loads((HERE / "screens-after.json").read_text())
used = set()
def after(screen, text):
    for key in (f"[{screen}] {text}", text):
        if key in CUTS:
            used.add(key); return CUTS[key]
    return text
cell = lambda s: s.replace("|", "\\|").replace("<", "&lt;").replace("*", "\\*")
verdict = lambda old, new: ("keep", "") if new == old or new is None else ("cut", "") if not new else ("shorter" if words(new) < words(old) else "other words", new)
table = lambda rows: "| Words | Verdict | New words |\n|---|---|---|\n" + "\n".join(f"| {cell(old)} | {v} | {cell(new)} |" for old, (v, new) in rows)

group = lambda name: name.split(":")[0] if name.split(":")[0] not in ("Open a folder", "Folder found", "Notice", "One mask", "Volume", "Another object", "Question", "Draw", "Next image after a decision", "An image that could not be read") else {"Open a folder": "Open a folder", "Folder found": "Open a folder", "Notice": "Notices"}.get(name.split(":")[0], "Image")
counts, parts, seen = [], {}, set()
for name, lines in screens.items():
    was = now = 0
    for line in lines:
        old = norm(line); new = after(name, old); was += words(line); now += words(new)
        if (old, new) not in seen:
            seen.add((old, new)); parts.setdefault(name, []).append((old, verdict(old, new)))
    if name in real:  # what the app shows now, and where the list says something else
        now = sum(map(words, real[name])); says = {after(name, norm(x)) for x in lines} - {""}; shows = {norm(x) for x in real[name]}
        if "-v" in sys.argv and not name.startswith("Connect") and (says ^ shows): print(f"## {name}\n  list only: {sorted(says - shows)}\n  app only:  {sorted(shows - says)}")
    else: now = 0
    counts.append((name, was, now))
if left := set(CUTS) - used:
    print("in cuts.txt, but on no screen:", *sorted(left), sep="\n  ")

# the command line, as it is printed
terminal, T, printed = json.loads((HERE / "terminal.json").read_text()), changes("cuts-terminal.txt"), json.loads((HERE / "terminal-after.json").read_text()); tused = set()
for name, text in terminal.items():
    t = norm(text); new = t
    for a, b in sorted(T.items(), key=lambda x: -len(x[0])):
        if (a := norm(a) if "N" not in a else a) in new: new = new.replace(a, norm(b or "")); tused.add(a)
    counts.append((name, words(t), words(norm(printed[name]))))
if left := {a for a in T if (norm(a) if "N" not in a else a) not in tused}:
    print("in cuts-terminal.txt, but not printed:", *sorted(left), sep="\n  ")


BEFORE = "86bed2a"  # the app as it was
was_ = lambda f: subprocess.run(["git", "show", f"{BEFORE}:./{f.relative_to(APP).as_posix()}"], cwd=APP, capture_output=True, text=True).stdout


def messages():
    M, rows = changes("cuts-messages.txt"), {}
    for f in sorted(APP.rglob("*.py")):
        if f.name in ("cli.py", "judgement.py") or f.parent.name == "judge":
            continue
        tree = ast.parse(was_(f)); skip = set()
        for n in ast.walk(tree):
            if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr): skip.add(id(n.body[0].value))
            if isinstance(n, ast.JoinedStr): skip |= {id(v) for v in ast.walk(n) if v is not n}
        for n in ast.walk(tree):
            s = "".join(v.value if isinstance(v, ast.Constant) else "{…}" for v in n.values) if isinstance(n, ast.JoinedStr) else n.value if isinstance(n, ast.Constant) and isinstance(n.value, str) else ""
            s = s.strip()
            if id(n) not in skip and "\n" not in s and len(s.split()) > 3 and re.search(r"[a-z] [a-z]", s) and not s.startswith(("import ", "POSIX")):
                new = s
                for a, b in M.items():
                    if a in new: new = new.replace(a, b); M[a] = b; tused.add(a)
                rows.setdefault(f.relative_to(APP).as_posix(), {})[s] = new
    if left := set(M) - tused: print("in cuts-messages.txt, but in no file:", *sorted(left), sep="\n  ")
    return rows


short = {}
for name, was, now in counts: short.setdefault(name, (was, now))
page = [(n, a, b) for n, a, b in counts if b and not n.startswith(("maskcheck", "Connect"))]; lab = [(n, a, b) for n, a, b in counts if n.startswith("Connect")]; term = [(n, a, b) for n, a, b in counts if n.startswith("maskcheck")]
total = lambda l: f"| **Together** | **{sum(a for _, a, _ in l):,}** | **{sum(b for *_, b in l):,}** | **{100 * sum(b for *_, b in l) / sum(a for _, a, _ in l):.0f}%** |"
numbers = lambda l: "| Screen | Before | Now | Left |\n|---|---|---|---|\n" + "\n".join(f"| {n} | {a} | {b} | {100 * b / a:.0f}% |" for n, a, b in l if a) + "\n" + total(l)
unreached = []
for line in (HERE / "cuts-unreached.txt").read_text().splitlines():
    if line.startswith("## "): unreached.append((line[3:], []))
    elif line and line[0] != "#": old, arrow, new = line.partition(" =>"); unreached[-1][1].append((old, verdict(old, new.strip() if arrow else None)))
head = (HERE / "head.md").read_text()
docs = json.loads((HERE / "docs.json").read_text())
body = head.replace("{left}", f"{100 - 100 * sum(b for *_, b in page) / sum(a for _, a, _ in page):.0f}%").replace("{screens}", numbers(page)).replace("{terminal}", numbers(term)).replace("{lab}", numbers(lab)).replace("{docs}", "| Page | Words before | Words now | Left |\n|---|---|---|---|\n" + "\n".join(f"| {k} | {a} | {b} | {100 * b / a:.0f}% |" for k, (a, b) in docs.items()))
body += "\n## Every text: the screens\n\nEach text stands under the first screen that shows it. `N` is any number, `IMAGE` the name of an image, `PATH` a folder.\n"
for name, rows in parts.items(): body += f"\n### {name}\n\n{table(rows)}\n"
body += "\n## Every text: the page, in rare states\n"
for name, rows in unreached: body += f"\n### {name[0].upper() + name[1:]}\n\n{table(rows)}\n"
body += "\n## Every text: the command line\n\n" + table([(a, verdict(a, b)) for a, b in T.items()]) + "\n\nEverything else it prints stays.\n\n## Every text: messages from Python\n\nFor the page, the terminal and a lab's software. The sentences of the judge (`judge/`) are agent I's, so they are not here. `{…}` is a value.\n"
for f, rows in messages().items(): body += f"\n### {f}\n\n{table([(a, verdict(a, b)) for a, b in rows.items()])}\n"
(HERE / "README.md").write_text(body)
print(total(page), total(term), sep="\n")
