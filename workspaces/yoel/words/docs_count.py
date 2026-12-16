"""Words in each page of the docs, without code, tables of links' addresses and prompts for agents: python3 workspaces/yoel/words/docs_count.py [COMMIT]"""
import pathlib, re, subprocess, sys
at = "shared/app/mask_inbox/docs"
def words(text):
    text = re.sub(r"^```.*?^```$", "", text, flags=re.M | re.S); text = re.sub(r"\]\([^)]*\)", "]", text)
    return sum(1 for w in re.split(r"[\s|]+", text) if re.search(r"[A-Za-z]", w))
total = 0
for f in sorted(pathlib.Path(at).glob("*.md")):
    text = subprocess.run(["git", "show", f"{sys.argv[1]}:{at}/{f.name}"], capture_output=True, text=True).stdout if len(sys.argv) > 1 else f.read_text()
    n = words(text); total += n; print(f"{n:6} {f.name}")
print(f"{total:6} all")
