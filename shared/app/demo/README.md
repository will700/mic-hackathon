# The public demo

_2026-12-17, Yoel with Claude. Status: built and tested on this laptop. Yoel said on 17 Dec that it may go online._

The app in a browser, with nothing to install. It is a folder of plain files: no server, no login, no database. Two things in one:

- **Samples that our judge has judged beforehand:** 23 lamella images (4 of them one scene with one mask each, for the overview), 3 vesicle volumes and 2 placenta volumes. They are there at once.
- **The visitor's own folder:** the tool's own Python runs inside their browser, with [Pyodide](https://pyodide.org). Nothing is uploaded. It takes the organisers' lamella folder as it comes.

## Build it and look at it

It needs the three datasets in `data/` (see the main `README.md`). The first build judges everything and takes a few minutes, the next ones a few seconds.

```
uv run shared/app/demo/build.py                                              makes data/_work/demo-site, and checks it
python3 -m http.server -d data/_work/demo-site 8344                          then open http://127.0.0.1:8344
```

Opened from disk, without a web server, it cannot load its files.

## Publish it

Any host for plain files will do, also in a folder of a bigger site. For example, as the explorer:

```
mkdir -p data/_work/publish && cp -R data/_work/demo-site data/_work/publish/try-grounded
vercel deploy data/_work/publish/try-grounded --prod --yes --scope YOUR-TEAM
```

The name of the folder becomes the name of the project, so the address is https://try-grounded.vercel.app (free on 17 Dec; `grounded-demo`, `grounded-app` and `grounded` belong to others).

**Is the repository public now?** Set `PUBLIC = True` in `build.py` and build again. Until then the first page and the docs say "The code will be public with our submission" where they would lead to it, and the build stops if a link to it is left.

That puts it on the open internet. Build again right before, so it has the newest page and judge.

## How it works

| File | Does |
|---|---|
| `build.py` | Judges the images with the app and the judge that comes with it, copies `mask_inbox/web` and `mask_inbox/docs` as they are, adds the results, checks the folder |
| `demo.js` | Loaded before `app.js`. Answers the page's calls to the tool from the prepared files, keeps the visitor's answers, replays the run, and draws the first page |
| `own.js` | Comes first. Starts the worker, saves files, draws the first page. For `?own`: opens the visitor's folder and passes the page's calls on to the worker |
| `inside.mjs` | The worker: gets Python and our code (25 MB, only when somebody opens a folder or the page Export), then answers calls and judges one image after the other |
| `inside.py` | What a browser lacks: threads, processes, a folder window, LZW. All the rest is `mask_inbox` as it is |
| `demo.css` | The strip at the top |

- **The page is the app's own page.** A change in `mask_inbox/web` is in the demo after the next build. `app.js` knows about the demo in a few places only, all marked `DEMO`.
- **If the page learns a new call to the tool,** `test_app.py demo` fails until `demo.js` knows it too. The same check gives the real tool and `demo.js` the same answers and compares what they say and the files they write.
- **Which images:** `PICKS` in `build.py`, with the reasons beside it. Nothing the judge said was changed.
- **A change in `results.py`, `server.py` or `approved.py`** can break `inside.py`. `test_app.py demo_inside` runs it on your computer, without threads and without `imagecodecs`, and compares it with the tool.
- **A new package in the tool** must also go in `PARTS` or `PURE` in `build.py`, if it exists for Pyodide. `PARTS` says which parts of SciPy and scikit-image go along.
- **The Python that goes to the browser has no comments,** as they name us and folders of our repository (`bare()` in `build.py`). The judge's version is a hash of its files, so the build writes down the real one (`versions.json`).
- **What the build refuses:** until the repository is public, our first names, its address and paths in it. Always: a path of this computer, an email address, a secret, an image that is not one of our 132 dev images, a mask that is not from one of the models, and a mask that is the same, pixel for
  pixel, as the one a person corrected.

## What is different from the tool

With samples:

- The run is a replay, faster than the real one.
- "Where your models go wrong" was worked out beforehand, so answers do not change it. The page says so.
- **Export** is the tool's own: the worker gets the results of the samples, what the visitor said, and the files it needs, one by one (`samples()` in `inside.py`). It is ready after about 5 s and the 25 MB, and the replay ends then. The 25 MB begin quietly when the pointer comes to Export and when the tour ends, never on the first page, and not where the browser saves data. The page shows how far they are. Earlier exports are kept while the page is open.
- The images of volumes and the masks of the placenta are too large for a free web host (100 MB for all), so Export has no such parts there and says so.
- The tour runs on the lamella images from the start. Check it with `uv run shared/app/test_tour.py --url http://127.0.0.1:8344/`. Back to the first page ends it. Who has answered something there gets a copy for it, and comes back to their own answers after it.

With the visitor's own folder, it is the same judge as in the installed tool: judge v7 needs no model file, so nothing is missing in a browser. What differs:

- One image at a time. A lamella image takes 1.5 to 2 s, the organisers' 169 images a bit over 5 minutes, a volume of 512 x 512 x 135 with 8 masks 40 s. The first images can be checked after 30 s.
- Volumes up to about that size, as a page gets 4 GB of memory at most. A larger one goes to the person, with the reason.
- TIFF files compressed with JPEG or JPEG 2000 cannot be read, and the page names the compression.
- The results are in the page only. It warns before it is closed, until an export, the approved masks or a table are saved.
- Of the organisers' lamella folder it shows all images, and the four masks as `pred_A` to `pred_D`. `key.csv`, which says which one a person corrected, is never opened.

With judge v7, compared on 17 Dec in Chrome: 7 lamella images and 3 vesicle volumes, with one, two, three and eight masks. Ranks, verdicts, sentences, places and error maps were the same as from the tool.

Measured on 16 Dec, on an 8-core laptop in Chrome, with the judge before. The results were the same as from the tool to the last bit on 20 lamella images, and in the engines of Safari and Firefox on 6 more.

## Rights

Lamella: CC BY 4.0, credited on the page. Vesicles and placenta: CC0, credited all the same. Checked on 16 Dec in the registry where Zenodo files its records (`api.datacite.org`). The records are in `CREDITS` in `build.py`. Pyodide is MPL 2.0, and comes unchanged.
