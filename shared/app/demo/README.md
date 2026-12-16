# The public demo

_2026-12-16, Yoel with Claude. Status: built and tested on this laptop, **not published**. Yoel decides when and where._

The app in a browser, with nothing to install: 19 lamella images, 3 vesicle volumes and 2 placenta volumes that our judge has judged beforehand. It is a folder of plain files. There is no server, no login and
no database, and what a visitor answers stays in their own browser.

## Build it and look at it

It needs the three datasets in `data/` (see the main `README.md`). The first build judges everything and takes a few minutes, the next ones a few seconds.

```
gh release download judge-weights -p '*loop*' -D data/_work/demo/models      once: the model for the volume with one mask
uv run shared/app/demo/build.py                                              makes data/_work/demo-site, and checks it
python3 -m http.server -d data/_work/demo-site 8344                          then open http://127.0.0.1:8344
```

Opened from disk, without a web server, it cannot load its files.

## Publish it

Any host for plain files will do, also in a folder of a bigger site. For example, as the explorer:

```
vercel deploy data/_work/demo-site --prod
```

That puts it on the open internet. The first time it asks for the name of the site, and later builds keep it. **Ask Yoel first.** Build again right before, so it has the newest page and judge.

## How it works

| File | Does |
|---|---|
| `build.py` | Judges the images with the app and the judge that comes with it, copies `mask_inbox/web` and `mask_inbox/docs` as they are, adds the results, checks the folder |
| `demo.js` | Loaded before `app.js`. Answers the page's calls to the tool from the prepared files, keeps the visitor's answers, replays the run, and draws the first page |
| `demo.css` | The strip at the top and the first page |

- **The page is the app's own page.** A change in `mask_inbox/web` is in the demo after the next build. `app.js` knows about the demo in a few places only, all marked `DEMO`.
- **If the page learns a new call to the tool,** `test_app.py demo` fails until `demo.js` knows it too. The same check gives the real tool and `demo.js` the same answers and compares what they say and the files they write.
- **Which images:** `PICKS` in `build.py`. The lamella images are those of the app's own sample but one (its
  question is too subtle to be the first that a visitor sees). One vesicle volume
  comes with only one of its eight masks, as a lab with one model has it, so a visitor sees that too. Nothing the judge said was changed.
- **What the build refuses:** a path of this computer, an email address, a secret, an image that is not one of our 132 dev images, a mask that is not from one of the models, and a mask that is the same, pixel for
  pixel, as the one a person corrected.

## What is different from the tool

- It cannot open a folder or connect to a lab. The first page says so and links to the quick start.
- The run is a replay, faster than the real one.
- "Where your models go wrong" was worked out beforehand, so answers do not change it. The page says so.
- It does not hand out the approved masks, only the tables. A corrected mask is shown but not written to a file. `decisions.csv` names the file that the tool would have written.
- "Take the tour" runs on the lamella images from the start. Who has answered something there gets a copy for the tour, and comes back to their own answers after it.

## Rights

Lamella: CC BY 4.0, credited on the page. Vesicles and placenta: CC0, credited all the same. Checked on 16 Dec in the registry where Zenodo files its records (`api.datacite.org`). The records are in `CREDITS` in `build.py`.
