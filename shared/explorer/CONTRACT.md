# 1.8 explorer: how the parts fit

A local web app to explore the three datasets of hackathon challenge 1.8 ("Segmentation quality assessment without
ground truth", Rosalind Franklin Institute). The reader is Yoel, a software person, not a microscopist: plain words,
no jargon without a one-line explanation.

## The challenge in one paragraph

Each dataset gives microscope images plus several candidate segmentations of each image, made by models of varying
quality. A few cases come with the true answer; most do not. The task is to score or rank the candidates per image
**without** the true answer, and say where a candidate is probably wrong. The explorer exists so we can see what good
and bad candidates look like and what signals might separate them.

## Layout

```
shared/explorer/     (run every command from this folder)
  common.py        paths: DATA (the repo's data/ folder), RAW[dataset] for fibsem, cryoet, placenta, WEB (data/_web, the derived cache), out_dir(), write_index()
  serve.py         python3 serve.py  ->  http://localhost:8018 ; /data/ maps to common.WEB
  live.py          python3 live.py   ->  http://localhost:8019 ; same, but open pages reload on every edit
  prep/<dataset>.py   one script per dataset: raw files -> small browser files in WEB/<dataset>/
  web/index.html, app.js, styles.css, lib.js     the frame. Do not edit these.
  web/views/<view>.js    one ES module per tab: task (the landing page), fibsem ("Lamella"), cryoet ("Vesicles"), placenta, techniques, learn
  web/vendor/      three.js r160 (import 'three' and 'three/addons/controls/OrbitControls.js' work offline)
```

## Rules for a dataset part (prep script + view)

- **You own exactly two files:** `prep/<dataset>.py` and `web/views/<dataset>.js`. Create no others, edit no others.
  If the frame is missing something, say so in your report; do not change it.
- **Prep script.** Starts with inline dependencies so `uv run prep/<dataset>.py` works with no setup:
  ```python
  # /// script
  # requires-python = ">=3.11"
  # dependencies = ["numpy", "tifffile", "imagecodecs", "pillow", "scikit-image"]
  # ///
  import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
  from common import RAW, out_dir, write_index
  ```
  Read from `RAW[dataset]` only. Write only inside `out_dir(dataset)`. Never write into the repository. No absolute
  paths, user names or machine names in code. Idempotent: skip outputs that already exist unless `--force`. Print
  progress. Must finish the whole dataset in a few minutes on a laptop; downsample hard. Keep `WEB/<dataset>/` under
  about 300 MB.
- **Index.** End with `write_index(dataset, {...})`. Required keys:
  `title`, `summary` (`cases`, `candidates_per_case`, `with_truth`, `what` one plain sentence, `hero` a path under
  `WEB/<dataset>/` to one representative picture) and `cases` (list; each has at least `id` and `thumb`). Everything
  else is yours to design. Paths in the index are relative to `WEB/<dataset>/`.
- **Numbers worth precomputing** (the point of the tool is to find signals that work without the answer): for every
  candidate, cheap measurable properties; for every pair of candidates of one case, their agreement (Dice or IoU); and
  where the true answer exists, each candidate's score against it. Store them in the index so the view can show
  "does agreement with the other candidates predict the true score?".
- **View.** `export async function mount(root, params)`; may return `{ route(params), unmount() }`. Load the index
  with `data('<dataset>/index.json')` from `lib.js` and show `notBuilt()` when it is null. Selecting a case sets
  `location.hash = '#/<dataset>/<caseId>'` and reacts in `route`. Release WebGL contexts and listeners in `unmount`.
- **Look.** Use the classes in `styles.css` (`split`, `rail`, `stage`, `well`, `lineup`, `tools`, `btn`, `tag`,
  `note`, `muted`, `num`) and the colours in `lib.js`. Chrome stays colourless: colour means a label class, a
  candidate, or the known answer. **Blue (`--truth`) is only ever the known answer** (ground truth or proofread
  label). Images and 3D sit in a `.well`. Sentence case, no all-caps labels, no decorative cards, no gradients, no
  emojis, no em dashes. Minimal: every control must earn its place.
- **Shared helpers in `lib.js`:** `h`, `data`, `raw`, `notBuilt`, `pct`, `fix`, `CANDIDATE`, `TRUTH`,
  `LAMELLA_CLASSES`, `isPhone()`, `icon(name)` (a small set of outline icons from Rune Icons: prev, next, down, eye,
  eyeOff, layers, cube, grid, chart, reset, external, check, x, info, play, pause, filter, pointer; use sparingly,
  always beside a word or with an `aria-label`) and `panZoom(canvas, view, { W, H, onChange, onTap })`. Use `panZoom` for every 2D
  canvas in a line-up instead of writing wheel, drag or pinch handling yourself: pass the same `view` object
  (`{ k: 1, x: 0, y: 0 }`, corner in image pixels) to every canvas so they move together. Draw with
  `ctx.setTransform(k, 0, 0, k, -x * k, -y * k)`.
- **The core picture is the line-up:** the image next to all its candidates, same crop, in sync (zoom, pan, slice),
  so the eye can compare them. Answers stay hidden until the reader asks ("Show answer"), so they can test their own
  eye first.
- **It must work on a phone.** Will explores it from his phone, so phone width (390 x 844) is a first-class target,
  not an afterthought.
  - No sideways scrolling of the page. Wrap wide tables and plots in `<div class="scroll-x">`. 16 px side gutters.
  - Tap targets at least 44 px. Sliders usable by thumb. Nothing that only works on hover: every hover detail must
    also be reachable by tap. Keyboard shortcuts are a bonus, never the only way (add previous and next buttons).
  - Under 760 px the frame already turns `.rail` into a sticky strip of thumbnails swiped sideways (keep the rail
    buttons to a thumbnail plus one short label; scroll the current one into view) and `.lineup` into a strip of
    panes swiped one at a time. Give every pane a caption that says which candidate it is, since only one or two
    are on screen at once. If stepping through candidates in place ("flicker" compare) reads better on a phone
    than swiping, add it.
  - `panZoom` handles touch: pinch zooms, and once zoomed in one finger pans; zoomed out, one finger scrolls the
    page. Do not set `touch-action` on those canvases yourself. In a 3D pane OrbitControls handles touch; set
    `touch-action: none` on that canvas only, keep the pane no taller than about 60% of the screen so the page can
    still be scrolled around it, and cap `renderer.setPixelRatio` at 2.
  - Keep it light for mobile data and a phone GPU: thumbnails a few kB, a slice image tens of kB, a mesh at most
    a few hundred kB. Load 3D meshes only when the 3D pane is opened (on a phone, behind a "Show 3D" button), and
    only for the candidates switched on. Never fetch a whole case's files up front.
- **Check your work.** Run the prep script on the real data, start `python3 serve.py 80xx` on a free port (not 8018),
  open your tab with `agent-browser` (headless; plain `agent-browser`, never `--session`, never `close --all`), take
  screenshots at desktop size and at 390 x 844 (`agent-browser set viewport 390 844`), look at them, fix what is wrong, and close your browser and server when done. Check the browser
  console for errors.
- **Library docs.** Before using a three.js, tifffile or scikit-image API you are not sure of, look it up:
  `npx ctx7@latest library <name> "<question>"` then `npx ctx7@latest docs <id> "<question>"`. three.js is pinned to
  r160.
- **Report back:** what the data really is (shapes, dtypes, value meanings, anything surprising), what you built,
  what you verified by looking, and anything that does not work.
