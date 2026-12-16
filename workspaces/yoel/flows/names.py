"""H2: every name in bold, in quotes or in code in the docs, the app's README and the tour: is it in the page, the command line or the files?
python3 workspaces/yoel/flows/names.py   prints those that are nowhere, with where they are written. A person looks at each."""
import pathlib, re
A = pathlib.Path(__file__).resolve().parents[3] / "shared/app"
files = [p for p in A.rglob("*") if p.is_file() and p.suffix in (".py", ".js", ".html", ".css", ".yaml", ".env", ".service", ".sh", ".json", ".mjs", ".nf", "") and p.name not in ("test_app.py", "test_browser.py", ".DS_Store") and "results" not in p.parts]
code = "\n".join(p.read_text(errors="replace") for p in files)
flat = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^<>\n]{0,200}>", " ", re.sub(r"\$\{[^{}\n]{0,200}\}", " ", s))).casefold()
where = flat(code) + code.casefold() + " ".join(str(p.relative_to(A)) for p in A.rglob("*")).casefold()
for f in [*sorted((A / "mask_inbox/docs").glob("*.md")), A / "README.md"]:
    text = f.read_text(); bare = re.sub(r"^```.*?^```", "", text, flags=re.M | re.S)
    names = [("bold", n) for n in re.findall(r"\*\*([^*\n]+)\*\*", bare)] + [("code", n) for n in re.findall(r"`([^`\n]+)`", bare)] + [("quote", n) for n in re.findall(r'"([^"\n]{2,60})"', bare)]
    for kind, n in dict.fromkeys(names):
        if n.strip(" .,:?").casefold() not in where:
            print(f"{f.name}:{text[:text.find(n)].count(chr(10)) + 1}  {kind}  {n}")
