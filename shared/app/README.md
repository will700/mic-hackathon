# The app: open a folder, watch it judge, answer the few questions it has

_2026-12-16, Yoel with Claude. Status: works from raw files to saved decisions on all three datasets, and with a lab's own software. **The judge is a placeholder.**
Formats: `docs/notes/2026-12-15-product-system-design.md`, "The interface"._

## Install and start

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) and nothing else. It brings its own Python.

```
uvx --from "git+ssh://git@github.com/will700/mic-hackathon#subdirectory=shared/app" maskcheck
```

- **This opens the inbox in your browser.** Choose your folder there, or click "Try it on sample images".
- The repository is private, so for now this needs access to it. Once it is public, `git+https://github.com/will700/mic-hackathon` works for anyone.
- From a copy on disk: `uvx --from path/to/mic-hackathon/shared/app maskcheck`.
- **To use it without a network,** install it once with `uv tool install` and the same address, then type `maskcheck`. `pipx install` and `pip install` work too.
- The first start takes some seconds longer.

```
maskcheck                                       opens the inbox in your browser
maskcheck demo                                  the same on the sample images, with the tour
maskcheck run FOLDER --object lamella           judges a folder without a page
maskcheck run FOLDER --object lamella --watch   keeps judging new images as they land
maskcheck view RESULTS                          opens the inbox on a run you already have
maskcheck serve FOLDER --object lamella         for a lab: the inbox, a watched folder, and cases by web call
```

**In this repository,** `uv run shared/app/run.py` does the same as `maskcheck`, without installing. The checks: `uv run shared/app/test_app.py`, about a minute.

`maskcheck` is a working name. To change it: `NAME` in `mask_inbox/__init__.py`, and two lines in `pyproject.toml`.

**Try it on our data:** start `uv run shared/app/run.py` with `--results data/_work/app/lamella`, then paste the full path of `data/fibsem` (132 images, about 30
seconds). `data/cryoet` and `data/placenta` open too. Without `--results`, results go into the folder you open, in a folder called `results`.

**Every score is invented.** The page, `run.json`, the case files, both tables and every answer about a case say so (`placeholder_scores`). Do not quote a score, or how many
cases land where.

## The sample and the tour

- **Six small lamella images,** each with the masks of three models, in `mask_inbox/sample` (1.7 MB). All are from our dev set. The masks a person corrected are not in there.
- **Credit:** Casper Berger and Michele Darrow, [Zenodo 24786597](https://doi.org/10.5281/zenodo.24786597), CC BY 4.0. We made them half as wide and half as high. Details: `mask_inbox/sample/CREDITS.txt`.
- `uv run shared/app/make_sample.py` makes them again from `data/fibsem`.
- **The tour never touches your own data.** The sample is a page of its own, `/sample/`, with its own run in a temporary folder. Your run carries on, and you come back to where you were.
- The sample always uses the placeholder judge, also with `--judge`, as the tour needs a case that the judge asks about. When there is a real judge, look at this again.
- "Sent back" starts empty. With the placeholder, none of the 132 dev images lands there at full size, and we did not change a mask to make one.

## Plug it into a lab

The lab's software sends cases, and gets each decision at its own web address.

```
maskcheck serve cases/ --object lamella --port 8321 --notify "https://lab.example/decisions?key=..."

curl http://127.0.0.1:8321/cases -F image=@grid3.tif -F model_1=@a.tif -F model_2=@b.tif     a new case, called grid3
curl http://127.0.0.1:8321/cases -F case=grid3 -F image=@new.tif -F model_1=@a.tif           "image again": replaces everything of grid3
curl http://127.0.0.1:8321/cases -F case=grid3 -F model_3=@c.tif                             "segment again": adds a mask, the image stays
```

**Cases in**
- **The answer comes at once:** 202 and `{"case": "grid3"}`. The files are then in `cases/images` and `cases/masks`. Saving files there yourself works too.
- **The field `image` is the image.** Every other file is a mask, and its field's name is the model. `case` is the name. Without it, the image's file name is used.
- **Anything else gets an error and one sentence,** `{"error": "..."}`, and nothing is saved. A file that is a TIFF but damaged is taken, and goes to a person.
- **Nothing is deleted.** What a new upload replaces goes to `cases/replaced/<time>/`.
- **The same files again change nothing,** so there is no new message. It is safe to send again when you got no answer.
- At most 1 GB in one upload. Save bigger volumes in the folder.

**Decisions out**

```json
{"event": "decided", "case": "grid3", "version": 2, "outcome": "reject", "mask": null, "decided_by": "person",
 "next_step": "image again", "mode": "balanced", "why": "A person asked for a new image.", "placeholder_scores": true}
```

- **`event`** is `needs_person` when a case waits for a person (`outcome` is then `review`), and `decided` when it is settled (`accept` or `reject`).
- **`mask`** is the model whose mask was accepted. **`next_step`** is `image again`, `segment again`, or null when the tool sent it back: it cannot tell which.
- **The highest `version` counts.** It goes up when the outcome changes or new files are judged. `mode` is the mode at that moment.
- **Answer with any 2xx, within 10 seconds,** also to a message you cannot use. Until then the same message comes again, after 1 second, then up to a minute apart,
  and the ones behind it wait. So a message can arrive twice: you know it by `case` and `version`.
- **Every message is in `results/messages.jsonl`,** with a line when it was delivered. Do not delete it, or the versions start again at 1.
- **If you start again with another address,** it gets what was not delivered yet and everything new, and not what the old address already had.
- The first time you use `--notify` on results you already have, it gets one message for each case.
- The page and the files show only the start of the address, as the rest may hold a secret. Other users of the same computer can see it in the list of running programs.

**From another computer:** `MASKCHECK_PASSWORD=... maskcheck serve ... --listen 0.0.0.0:8400` opens a second address. It takes cases and nothing else, and only with
`-H "Authorization: Bearer ..."`. The connection is not encrypted, so put it behind your own HTTPS. The page stays on this computer.

**If the run itself fails,** for example as the disk is full, the page says so. Cases that come in are still saved if they can be. Click "Try again", or start the same command again.

## Plug in a judge

```
uv run shared/app/run.py run FOLDER --object lamella --judge path/to/file.py:function
```

- It must return what `shared/interface/judgement.py` checks. The app runs that check on every case.
- A judge that crashes, or fails the check, sends that case to a person with the reason.
- A judge counts as a placeholder until its own file says `my_judge.placeholder = False`.
- The page draws the limits of each mode only if the judge gives them: `my_judge.cuts = {"cautious": (accept from, send back below), ...}`.
- In a judge's `map`, the app marks a pixel from 0.5 up.
- `spacing` is the pixel size in nm for each axis, or None. Only the lamella set has it.
- It may need more packages: `uv run --with torch shared/app/run.py ...`, or `uvx --with torch --from ...`.
- A changed judge judges every case again. The app looks at all `.py` files beside it, but not at a model's weights.
- **Reasons:** today the check accepts only `image_fit`, `physics` and `disagreement`, and each may be None. Everything after the check, on the page and in `scores.csv` (one
  column for each, at the end), takes a list of any length with any names. If the team changes the groups, change the checker and `reasons()` in `mask_inbox/judging.py`.
- There is no time limit. If a judge hangs, the page and the terminal say after a minute which case it is on. Stop the run, and it continues from there next time.

## What it promises

- **A failure is never an Accept.** An unreadable file, a wrong shape, an empty mask or a crash goes to a person. If one of several masks is bad, the rest are still judged, but
  a person decides.
- **Stopping loses nothing.** A case counts once its own file is written. A run continues where it stopped, and tries failed cases again.
- **The person wins.** Their lines in `answers.jsonl` are only added to. A decision holds while the content of the image and masks is the same (for files over 64 MB: size and
  date). An answer about a place also needs the same judge, as another judge marks other places.
- **A changed file never undoes a decision in silence.** The case goes back to the person and says why. The exception is a change they asked for: after "Retake the image" a new
  image is judged as a new case, and so are new masks after "Redo the masks".
- **The tool never touches a file it did not make.** It refuses a results folder that holds someone else's `scores.csv`.
- **The judge never sees** the names of the mask sources. The human-corrected lamella mask, the true masks and the 37 holdout images are never opened.
- **Only this computer** can reach the page, and other websites in the same browser are refused. `--listen` opens a second address for cases, and never the page.

## How it fits together

| File | Does |
|---|---|
| `run.py`, `mask_inbox/cli.py` | Start here: the commands. `run.py` runs them from the repository |
| `pyproject.toml`, `hatch_build.py` | The package. While it is built, it gets a copy of `shared/interface/judgement.py`, which stays the only one in the repository |
| `mask_inbox/readers.py` | Folder to cases, TIFF to arrays. Our three datasets have a small reader each |
| `mask_inbox/judging.py` | One case: read, judge, check, find the places, write |
| `mask_inbox/results.py` | The results folder, what the person said, and the run |
| `mask_inbox/server.py` | The page's server, and the web address for cases |
| `mask_inbox/lab.py` | A lab's two ends: uploads into the folder, decisions out to its address |
| `mask_inbox/placeholder.py` | The stand-in judge, from the mock-up |
| `mask_inbox/__init__.py` | The working name (one constant) and the kinds of object |
| `mask_inbox/web/` | The page. It started as a copy of `workspaces/yoel/mockup/app`. Its rules: `design-system.html` there |

**Size and speed** (8-core laptop with 16 GB, placeholder judge, not a claim about a real one): a lamella image takes 0.3 to 1.6 s and four run at once, 0.9 GB in all. A 512 cubed placenta volume with 10 masks
takes about 42 s and 2.5 GB. Big volumes run one at a time. The page gets small pictures: at most 768 pixels wide, or 64 slices of 256.

## Not built yet

The docs section. Also: pinch zoom on a phone, and masks in anything but TIFF.

**Not tested:** Windows and Linux, network drives, a judge that uses the graphics card, and `serve` behind a real HTTPS server or left running for days.

**Good to know:** in the CSV files, a name that starts with `=`, `+`, `-` or `@` gets a `'` in front, or a spreadsheet would run it as a formula.
