"""Build a stand-alone copy of the explorer's Explain tab, to publish as a claude.ai artifact.

    python3 workspaces/will/explain-artifact/build.py        writes workspaces/will/explain-artifact/dist/ (not in git)

Nothing is rewritten by hand: the files are those of shared/explorer/web/, with two changes an artifact needs.
  - Links. An artifact passes only a plain #name to the address bar, so "#/explain/<section>" becomes "#<section>",
    and a link to another tab of the explorer goes to the live site.
  - The page. index.html here mounts views/explain.js alone, without the other tabs or three.js, and results/tests.json
    keeps only the tests this tab shows.
To update the artifact after the tab changes: run this, then publish dist/ again (its link is in this folder's README.md)."""
import json, pathlib, re, shutil
HERE = pathlib.Path(__file__).resolve().parent; WEB = HERE.parents[2] / "shared/explorer/web"; OUT = HERE / "dist"
SITE = "https://seg-explorer.vercel.app/"
TABS = "learn|task|samples|fibsem|cryoet|placenta|techniques|results"

def links(text):
    text = text.replace("#/explain/", "#")
    return re.sub(rf"#/({TABS})\b", lambda m: SITE + m.group(0), text)

if OUT.exists(): shutil.rmtree(OUT)
(OUT / "views").mkdir(parents=True); (OUT / "results").mkdir()
for f in ("lib.js", "styles.css"): shutil.copy(WEB / f, OUT / f)
for f in ("views/explain.js", "views/explain_diagrams.js", "explain.json"): (OUT / f).write_text(links((WEB / f).read_text()))
for f in ("explain.json", "techniques_examples.json"): (OUT / "results" / f).write_text(links((WEB / "results" / f).read_text()))
# of the Results tab's 150 tests the Explain tab reads only the 17 of the overnight run (one per technique card)
tests = [t for t in json.loads((WEB / "results/tests.json").read_text())["tests"] if t["ds"] == "overnight"]
(OUT / "results/tests.json").write_text(links(json.dumps({"tests": tests}, indent=1)))
for f in sorted((WEB / "results").iterdir()):
    if f.suffix in (".webp", ".mp4"): shutil.copy(f, OUT / "results" / f.name)

doc = json.loads((OUT / "explain.json").read_text()); ids = [s["id"] for s in doc["sections"]]
assert all(re.fullmatch(r"[a-z0-9-]+", i) for i in ids), ids   # an artifact's hash: letters, digits and hyphens only
(OUT / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Which segmentation can you trust? Explained</title>
<meta name="claude:search" content="A plain-words explainer of a tool that judges microscope image segmentations (masks) when no correct answer exists: electron microscopy lamellae, vesicles and placenta. Twelve short sections with diagrams, a clickable architecture diagram, interactive demos, example pictures and the measured results. Read it section by section from the list on the left. Also called the Explain tab of the segmentation explorer, a project explainer or a method overview.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<link rel="stylesheet" href="styles.css">
</head>
<body>
<header class="bar">
  <a class="brand" href="#{ids[0]}">Which segmentation can you trust?</a>
  <nav id="nav"><a href="#{ids[0]}" aria-current="page">Explain</a><a href="{SITE}" target="_blank" rel="noopener">Full explorer</a></nav>
</header>
<main id="view"></main>
<script type="module">
import {{ mount }} from './views/explain.js';
const root = document.getElementById('view');
const params = () => {{
  const p = location.hash.replace(/^#\\/?/, '').split('/').filter(Boolean).map(decodeURIComponent);
  return p[0] === 'explain' ? p.slice(1) : p;
}};
try {{
  const view = await mount(root, params());
  addEventListener('hashchange', () => view?.route?.(params()));
}} catch (err) {{
  console.error(err);
  root.innerHTML = '<div class="empty"><h2>This page failed to load</h2><p></p></div>';
  root.querySelector('p').textContent = String(err.message || err);
}}
</script>
</body>
</html>
""")
n = sum(1 for f in OUT.rglob("*") if f.is_file()); size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
left = [f.name for f in (OUT / "views").iterdir() if "#/" in f.read_text()] + [f for f in ("explain.json",) if re.search(r"\(#/", (OUT / f).read_text())]
print(f"{n} files, {size / 1e6:.1f} MB in {OUT}; sections: {' '.join(ids)}; files with an old-style link left: {left or 'none'}")
