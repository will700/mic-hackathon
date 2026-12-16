# The monkey in the porcelain shop: what broke

_2026-12-16, Yoel with Claude (agent M). Source: `monkey.py` here (random clicks and keys with a seed, checked against the files after every step) and sessions by hand. Status: first afternoon done (14:25 to 17:45). Open: 20 and 23, both small._

Play a failure again: `uv run workspaces/yoel/monkey/monkey.py --replay workspaces/yoel/monkey/replays/FILE.json`. It says STILL BREAKS or "does not break any more".
Sessions without a browser: `uv run workspaces/yoel/monkey/by_hand.py workspaces/yoel/monkey/people/FILE.py`.

**In short:** 7,220 random steps in 27 runs, 920 random actions against `approved/`, and ten sessions by hand. 24 finds. Five were serious: one double click, or one key held or tapped on, accepted images nobody had looked at (1, 4, 16), a decision that
the page called "not saved" counted (2), and an accepted mask was not the one on the screen (12). All five are fixed and were played again. The last full round, on d55e1c3 (`main` of 16:55 with the four fixes of M), found nothing new, and neither did 150 steps on `main` of 17:10.

**Not tried:** whole volumes (only pieces of two vesicle volumes, 300 x 300 pixels, 8 and 40 slices), placenta, Safari and Firefox, Windows and Linux, a real phone or finger (only a window of that size), the container, the public demo, `--wait`,
MRC and PNG files, thousands of real TIFF images, and a real Mac folder window (a stand-in answered, so that nothing opened on the screen).

## What broke

| # | What | Steps | Seen on | For | Status |
|---|---|---|---|---|---|
| 1 | **One double click on Accept accepts two images.** The second was never really on screen. Same for "Retake the image" | `replays/double-click-accepts-two.json` | 36a86bf | B, `app.js` `settle` | **fixed** in 0519030, replayed: gone |
| 2 | **Full disk: a decision counts although the page said "not saved".** The line is in `answers.jsonl`, then writing `decisions.csv` fails and the whole call is reported as failed. `decisions.csv` still says "tool". A refused batch of 60 answers left 6 that count | `people/full_disk.py` | 8208b90 | `results.py` `say`, `add_lines`, `tables` | **fixed** in adde595, replayed: what the page says is true |
| 3 | One double click on an answer also answers the next place | `replays/double-click-answers-two.json` | 36a86bf | B, `app.js` `answer` | **fixed** in 0519030, replayed: gone |
| 4 | A held A decides image after image (known from critics round one, kept to see it gone) | `replays/held-key-decides.json` | 36a86bf | B | **fixed** in 0519030, replayed: gone |
| 5 | Answer a place, then leave for "All images" before it is saved: `TypeError: Cannot set properties of null (setting 'innerHTML')` in `panel`, called by Undo | seed 11, step 323, not cut down yet | 36a86bf | B | **fixed** in f470f44 (`here_`), not seen again |
| 6 | Someone deletes `answers.jsonl` while the tool is open: the page still shows the old decisions, and the next decision starts a new file without them. They were still in memory | `people/messy.py` | 54629ba | `results.py` `listen`, `say` | **fixed** by M in c7d71bd, check `careless people` |
| 7 | An image name of 200 characters makes the page 1,807 px wide in a window of 1,280 | open such an image | 36a86bf | C | **fixed** in 541cb66, looked again: gone |
| 8 | "Undo decision" and its close button lie under "7 images left" and the arrows, at 1280 x 800 | decide on an image with a long name | 36a86bf | C | **fixed** in 541cb66, looked again: gone |
| 9 | The results can be saved inside `images/` (or `masks/`). The tool then counts its own files as "5 other things in these folders" | `people/wrong_folders.py` | 54629ba | `results.py` `Store` | **fixed** by M in c7d71bd, check `careless people` |
| 10 | USB stick gone: "That could not be saved or read. No such file or directory." True, but does not say that the folder is gone. The page goes on as if all is well until then | `people/messy.py` | 54629ba | `server.py` `answer` | **fixed** by M in c7d71bd, check `careless people` |
| 11 | Who picks the results folder is told that it needs "images, and masks". It could say that these are results, and whose | `people/wrong_folders.py` | 54629ba | `readers.py` `scan` | **fixed** by M in c7d71bd, check `careless people` |
| 12 | **Accept a corrected mask, then change an answer: the file keeps the old answer, the picture shows the new one.** The page says only "You accepted mask 2, with your corrections". Nothing says that the accepted file differs from what is on screen | `img_0169`: name another material at two places, accept, open it again, click a pin, change the answer | 8208b90 | B | **fixed** in f470f44: answers are locked until the decision is undone |
| 13 | "Connect your lab" with the wrong kind of object, or the wrong folder: every image fails, and there is no way back. "This window works for your lab": the tool must be stopped and started again | `#/connect`, choose Vesicles for a lamella folder | 54629ba | G, `connect.js`, `server.py` `connect` | **fixed**, tried again at 17:45: connected with the wrong kind, left, opened again, the decision was still there |
| 14 | **A slower double click (0.45 s) on an answer still answers the next place too.** The fix for 1 and 3 looks only at the time (0.4 s), not at the click count. Accept is safe: one decision at 0.15, 0.3, 0.45 and 0.6 s. Also: a triple click on "Something else" answers with whatever appears under the mouse | `replays/slow-double-click-answers-two.json` | de51ba5 | B, `app.js` `meant` | **fixed** in e516a9e, replayed: gone |
| 15 | On a phone the menu "How often should it ask you?" runs off the left edge: "w often should it ask you?" | inbox at 390 x 844, press "Balanced" | de51ba5 | C | **fixed** in 89055ea: both menus go from 16 to 374 px of 390 |
| 16 | **The key A answered "picture A" and also meant "Accept".** Who tapped A for each question accepted the image with the next tap: 40 taps, 13 answers, three images accepted | `replays/key-a-answers-then-accepts.json` | 3c5ea25 | B | **fixed** in 481c177 (Accept is Y) |
| 17 | The start page was unusable: "Choose a folder" and "Try it on sample images" covered the left half, as the A and B pictures had the same style name | any window, `#/start` | 3c5ea25 | B or C, `.pair` | **fixed** on `main` before it was reported |
| 18 | A file in `approved/` that somebody else overwrites or deletes is put back only when the folder is opened again or exported, not while the page is open. 20 s later and after another decision the wrong file was still there. Until then "ready" counts it. The docs do not say when | overwrite one, wait, look | 3c5ea25 | K, `approved.py` `look`, or a sentence in `reading-the-results.md` | **fixed** (K): while the page is open the folder is looked at about every half minute, and `reading-the-results.md` says so. The try at 17:45 waited 15 s |
| 19 | **Leave the last question of the tour for the inbox** (browser back, or "All images"): the tip stays, says "What changed is brighter in the image. Accept it to finish" and frames nothing. The tour's loop has died with a `TypeError`. "Skip the tour" and the page itself still work | `replays/tour-left-in-the-middle.json` | 5dadfea | C, `app.js` `tourFrame`: `step.on` can be an empty text, so `const el = step.on ? $(step.on) : null` | **fixed**, replayed at 17:45: gone |
| 20 | Other computers: 60 silent lines opened by somebody without a key keep the lab's own call out. It was dropped after 11 s. They end after 30 s each | `people/no_key.py`, at the end | 9d7f49e | G, `server.py` `Second` | open, small. Tried again at 17:45 |
| 21 | "Another object" may be called "Background". Then both answers read "Background, what surrounds it" with the key 0, and they mean the opposite | `people/names.py` | d55e1c3 | I, `kinds.py` `kind`: refuse it | **fixed**, tried again at 17:45: refused with a clear sentence |
| 22 | A material called `constructor`, `toString` or `__proto__` gets "function Object() { [native code] }" as its explanation. No harm beyond that | numbers 1 to 4 with these names, key E | d55e1c3 | I, `app.js` `CLASS_NOTE`: ask with `Object.hasOwn` | **fixed** (`Object.hasOwn`) |
| 23 | Numbers in the masks that nobody explained: "The mask from model_1 uses class number 4, and nobody has said what that means", and below it "Fix the file and run the tool again". The file is fine: the way on is to open the folder again and say what 4 is | say what 1 to 3 are, not 4 | d55e1c3 | I, the `fix` sentence | **fixed** (overseer), with a check |
| 24 | A folder of flat images with one **colour picture** in it: "some of these images are volumes. Is it the right object?" The tool takes the three colours for depth. The check `readers` on `main` fails on this since 17:02 | `test_app.py readers` | 5cba54d | K, `kinds.py` `unfit` | **fixed** in e8d97ba |

**Not settled yet,** seen once by the dumb monkey and perhaps its own mistake: a decision in the file that the monkey did not count (seed 11, step 217, on 36a86bf). Not seen again in the 5,870 steps since.

## Not a bug

- "Undo decision" brought back less than the monkey expected: it had mixed up the state before the decision with the state before a later answer.
- Answers gone after the folder was opened as another kind of object: they are in the file, and back as soon as the right kind is chosen.

## What held

**Names and numbers** (`people/names.py`): HTML, quotes, lines that run backwards and 41 letters are refused with a clear sentence. Two class numbers swapped after a decision: the image comes back to the person and its mask leaves `approved/` at once.
Swapped back: both are there again. Another name for the object: refused, as the decisions are about the old one.

**Nobody got in at the second address without the key** (`people/no_key.py`): no key, an empty one, the start that the page shows, the hash, other ways of asking, two keys in one call, a second call hidden in the first, rubbish. With the key only cases and
decisions are there. 14 odd names for a case and 7 for a mask: no file outside the folder. The key is in no file on disk. 300 guesses at once: one was looked at.

**Three windows on one image:** all show a decision within two seconds. Two windows that decide the opposite at the same moment: one decision counts, the other window says so, three of three times. **With the keyboard only:** from the inbox to
a decision and back with Undo.

**No wrong or old mask got into `approved/`** (`people/approved.py`, also with `SEED` and `STEPS`). Six seeds, 920 actions: accept, with corrections (60), send back, undo, other modes, two windows at once, mask files swapped before and during an Accept,
the tool killed 24 times, files written into the folder. After each action, without waiting, the pixels of every file there were compared with what was accepted at that moment.

**A or B saves what was pressed.** In 26 places, at both sizes, the material was read from the pixels of the picture and compared with the file: 26 right.

**What was accepted is what was meant.** Seven answers and a drawn spot, then: accept with corrections, undo, accept as it came in, send back, accept with corrections. After each step `decisions.csv`, `answers.jsonl` and `corrected/` agreed, and
in the corrected mask only pixels inside the outlines had changed, to the materials that were named.

Wrong folders (3,000 photos, empty, the masks folder itself, one file, no rights, a link to itself, colour pictures, half a path): each gets one clear sentence and nothing is written. The stick pulled out and put back: no decision lost. Masks or
image swapped after a decision: back to the person, never accepted in silence. Files dated in 2096, an image deleted or renamed, `run.json` damaged, a mask cut in half during the run: right each time.
