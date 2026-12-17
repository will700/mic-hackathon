"""Write index.html into data/_work/video/for-edit/: one page that plays every clip and shows every still of the video folder, by part, with the
notes of INDEX.md (made by collect.py). Run collect.py first. The page and its files are published as a private claude.ai artifact, only with
Will's yes (17 Dec: yes to a gallery page); see README.md for the link.

usage: python3 collect.py && python3 gallery.py   (then update the artifact: README.md, "The gallery page")
"""
import html, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
DST = os.path.abspath(f"{HERE}/../../../data/_work/video/for-edit")  # the folder collect.py fills

lines = open(f"{DST}/INDEX.md").read().splitlines()
parts, cur = [], None
for ln in lines:
    m = re.match(r"## (\S+): (.*)", ln)
    if m: cur = {"dir": m[1], "title": m[2], "items": []}; parts.append(cur); continue
    m = re.match(r"- `([^`]+)`(?: \(([\d.]+ s)\))?(?:: ?(.*))?$", ln)
    if m and cur: cur["items"].append((m[1], m[2] or "", m[3]))

e = html.escape
cards = []
for p in parts:
    out = []
    for name, dur, note in p["items"]:
        note = note or ""
        path = f"{p['dir']}/{name}"
        if name.endswith("/"):  # a folder of stills, e.g. captions/
            for f in sorted(os.listdir(f"{DST}/{path}")):
                out.append(f'<figure><img src="{e(path + f)}" alt="{e(f)}" loading="lazy" class="alpha"><figcaption><b>{e(f)}</b>{e(note)}</figcaption></figure>')
            continue
        if not os.path.exists(f"{DST}/{path}"): continue
        media = (f'<video src="{e(path)}" controls muted loop playsinline preload="metadata"></video>' if name.endswith(".mp4")
                 else f'<img src="{e(path)}" alt="{e(name)}" loading="lazy">')
        out.append(f'<figure>{media}<figcaption><b>{e(name)}</b>{" · " + e(dur) if dur else ""}<br>{e(note)}</figcaption></figure>')
    nav_id = p["dir"].replace("_", "-")
    cards.append(f'<section id="{nav_id}"><h2>{e(p["title"])}</h2><div class="grid">{"".join(out)}</div></section>')
nav = "".join(f'<a href="#{p["dir"].replace("_", "-")}">{e(p["title"].split(":")[0])}</a>' for p in parts)
n = sum(len(p["items"]) for p in parts)

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Grounded video: every clip</title>
<meta name="claude:search" content="A gallery of every clip and still made for a short hackathon video about judging segmentation masks without ground truth. Clips play in place, grouped by the part of the video they belong to, each with a one-line note on what it shows. White page, blue accents, like an editor's bin of footage.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#111317);--ink:light-dark(#141414,#eceef2);--sub:light-dark(#66625a,#a3a7b0);--line:light-dark(#e4dfd3,#2a2e36);--card:light-dark(#fbfaf6,#191c22);--blue:light-dark(#1d5fe0,#7aa6ff)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}}
header{{max-width:1240px;margin:0 auto;padding:40px 20px 12px}}
h1{{font-size:clamp(32px,5vw,48px);line-height:1.05;margin:0 0 12px;font-weight:700}}
header p{{margin:0;color:var(--sub);max-width:70ch}}
nav{{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line);display:flex;gap:6px;overflow-x:auto;padding:10px 20px}}
nav a{{flex:none;color:var(--blue);text-decoration:none;font-weight:600;padding:10px 14px;border-radius:999px}}
nav a:hover,nav a:focus-visible{{background:var(--card);outline:2px solid var(--blue)}}
html{{scroll-padding-top:72px}}
section{{max-width:1240px;margin:0 auto;padding:28px 20px}}
h2{{font-size:26px;margin:0 0 16px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,360px),1fr));gap:20px}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}}
video,img{{display:block;width:100%;aspect-ratio:16/9;object-fit:contain;background:#fff}}
img.alpha{{background:#3a3f48}}
figcaption{{padding:10px 14px 14px;font-size:14px;color:var(--sub)}}
figcaption b{{color:var(--ink);font-weight:600;overflow-wrap:anywhere}}
footer{{max-width:1240px;margin:0 auto;padding:20px 20px 48px;color:var(--sub);font-size:14px}}
</style></head><body>
<header><h1>Grounded video: every clip</h1>
<p>All {n} pictures and clips for our video and write-up, in the order of the script, each with what it shows. Click a clip to play it. Words go in the voice, not on screen. Script and sources: docs/notes/2026-12-17-video-script.md in the repo.</p></header>
<nav class="scroll">{nav}</nav>
{"".join(cards)}
<footer>Made by workspaces/will/video/collect.py and gallery.py from the team's real data; lamella pictures use dev images only. Yoel's screen films for parts 3 and 5 are on his laptop and not here.</footer>
</body></html>"""
open(f"{DST}/index.html", "w").write(page)
print(f"{DST}/index.html", n, "items")

# Stage plain copies (the artifact tool refuses hard links) and list them in the form publish_files takes.
import json, shutil, sys
STAGE = os.path.realpath(f"{HERE}/../../../data/_work/video/gallery-stage")
shutil.rmtree(STAGE, ignore_errors=True)
files = []
for root, _, names in os.walk(DST):
    for f in names:
        if f == "INDEX.md": continue
        rel = os.path.relpath(f"{root}/{f}", DST); os.makedirs(os.path.dirname(f"{STAGE}/{rel}"), exist_ok=True)
        shutil.copyfile(f"{root}/{f}", f"{STAGE}/{rel}"); files.append({"as": rel, "path": f"{STAGE}/{rel}"})
json.dump(sorted(files, key=lambda x: x["as"]), open(f"{STAGE}/files.json", "w"), indent=0)
print(f"staged {len(files)} files in {STAGE}; list for publish_files: {STAGE}/files.json (send at most ~60 MB per call)")
