# The monkey in the porcelain shop: what broke

_2026-12-16, Yoel with Claude (agent M). Source: `monkey.py` here (random clicks and keys with a seed, checked against the files after every step) and sessions by hand. Status: **running**, updated after each round._

Play a failure again: `uv run workspaces/yoel/monkey/monkey.py --replay workspaces/yoel/monkey/replays/FILE.json`. It says STILL BREAKS or "does not break any more".
Sessions without a browser: `uv run workspaces/yoel/monkey/by_hand.py workspaces/yoel/monkey/people/FILE.py`.

## What broke

| # | What | Steps | Seen on | For | Status |
|---|---|---|---|---|---|
| 1 | **One double click on Accept accepts two images.** The second was never really on screen. Same for "Retake the image" | `replays/double-click-accepts-two.json` | 36a86bf | B, `app.js` `settle` | open, sent |
| 2 | **Full disk: a decision counts although the page said "not saved".** The line is in `answers.jsonl`, then writing `decisions.csv` fails and the whole call is reported as failed. `decisions.csv` still says "tool". A refused batch of 60 answers left 6 that count | `people/full_disk.py` | 8208b90 | `results.py` `say`, `add_lines`, `tables` | open, sent |
| 3 | One double click on an answer also answers the next place | `replays/double-click-answers-two.json` | 36a86bf | B, `app.js` `answer` | open, sent |
| 4 | A held A decides image after image (known from critics round one, kept to see it gone) | `replays/held-key-decides.json` | 36a86bf | B | open |
| 5 | Answer a place, then leave for "All images" before it is saved: `TypeError: Cannot set properties of null (setting 'innerHTML')` in `panel`, called by Undo | seed 11, step 323, not cut down yet | 36a86bf | B, `app.js`: after `await tell`, look whether this image is still on screen | open |
| 6 | Someone deletes `answers.jsonl` while the tool is open: the page still shows the old decisions, and the next decision starts a new file without them. They were still in memory | `people/messy.py` | 54629ba | `results.py` `listen`, `say` | open, small |
| 7 | An image name of 200 characters makes the page 1,807 px wide in a window of 1,280 | open such an image | 36a86bf | B or C, `.top .strong` | open |
| 8 | "Undo decision" and its close button lie under "7 images left" and the arrows, at 1280 x 800 | decide on an image with a long name | 36a86bf | B or C, header of an image | open |
| 9 | The results can be saved inside `images/` (or `masks/`). The tool then counts its own files as "5 other things in these folders" | `people/wrong_folders.py` | 54629ba | `results.py` `Store` | open, small |
| 10 | USB stick gone: "That could not be saved or read. No such file or directory." True, but does not say that the folder is gone. The page goes on as if all is well until then | `people/messy.py` | 54629ba | `server.py` `answer` | open, small |
| 11 | Who picks the results folder is told that it needs "images, and masks". It could say that these are results, and whose | `people/wrong_folders.py` | 54629ba | `readers.py` `scan` | open, small |

**Not settled yet,** each seen once by the dumb monkey and perhaps its own mistake: a decision undone to "nothing" where an older decision stood (seed 12, step 60); answers of an image gone after "Connect your lab" with another kind of
object chosen (seed 13, step 25); a decision in the file that the monkey did not count (seed 11, step 217).

## What held

Wrong folders (3,000 photos, empty, the masks folder itself, one file, no rights, a link to itself, colour pictures, half a path): each gets one clear sentence and nothing is written. The stick pulled out and put back: no decision lost. Masks or
image swapped after a decision: back to the person, never accepted in silence. Files dated in 2096, an image deleted or renamed, `run.json` damaged, a mask cut in half during the run: right each time.
