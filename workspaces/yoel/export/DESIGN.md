# Exports: what leaves the tool, for whom, and from when

_2026-12-16, for Yoel, by the overseer. Source: Yoel's question after the call ("if the idea is that we have a flowing stream, what window of results is being exported?"), the team's points on the call (`docs/notes/2026-12-16-team-call-app-feedback.md`, 10 to 12), and today's code. Status: built (agent K, 16 Dec, 21:30); the four places where the code taught us something else are corrected here and marked [built]. Picture: `mockup.html` (open it in a browser)._

**One folder is always current and is for software. An export is a snapshot for a purpose, with a window it states itself.**

## What is wrong today
- Seven downloads in a menu. Each means "everything until now" and does not say so. In a lab that runs for weeks, the second export repeats the first.
- Nobody can tell afterwards what an export held: no date, no window, no judge, no count of what was missing.
- A decision that is changed after an export is never noticed by whoever has the file.
- Two kinds of reader get one list: a program wants the raw mask, a person wants to see it.

## Two ways out, and when to use which

| | For | What it is |
|---|---|---|
| **The live folder** `results/approved` with `decisions.csv`, and a lab's messages | Software that goes on by itself | Always now. No export needed, and nothing changes here |
| **An export** | A person: hand it on, train on it, put it in a paper, keep a record | A copy that never changes, of a stated window |

## Which images: the window
- **New since the last export.** Every image whose outcome is new, changed or taken back since then. The first choice where images keep coming (a connected lab, a watched folder) and after a first export.
- **All.** The first choice for a folder that was opened once.
- **From a day to a day,** by the time of the decision that holds now.

[built] The window is not cut by the clock, and not by the order number of `GET /decisions?after=` either: that number only exists with a connected lab, and no number can say "taken back". Each export notes what it gave for each image (`results/exports.jsonl`), and "new" is what differs from that. With a connected lab, `export.json` also names the number (`decisions_after`).

[built] "The last export" is the last one that held at least the parts ticked now. Else somebody who took pictures at 14:00 and then masks "new since the last" would never get the masks from before 14:00. So a tick can change the count, and the page names the parts when a later export held others.

The note stands when a person deletes an export, as the tool cannot know whether they still have it. "All" is always there.

Images that still wait for a person are left out and counted: "6 images still need you and are left out." [built] Except in the ranking of "All": the order is the tool's and needs no decision, and the challenge wants every volume. Exactly one state of each image is in an export: the one that holds at the moment of the press.

**What changed since matters most in a stream.** The table of an export has a column `change`: `new`, `changed`, or `taken back`. Taken back means: you had a mask of this image in an earlier export, do not use it any more. The list of earlier exports says "2 decisions changed since".

## What: six parts, three starting points

| Part | Form | For my software | To train a model | To look at |
|---|---|---|---|---|
| Approved masks | The lab's file type and class numbers, untouched | yes | yes | |
| Decisions | CSV, one row for each image, with `change` | yes | yes | yes |
| Ranking and scores | CSV, best mask first. Also `ranking.csv` in the challenge's own form: one column `file`, grouped by volume, best first | | | |
| Error maps | TIFF with doubt from 0 to 1 as the page shows it; CSV with position and value, only where there is doubt; CSV of places | | | |
| Pictures | PNG in the colours of the page: the mask on the image, and the error map with its scale | | | yes |
| Images | The lab's own files of the accepted masks, in the layout images/ and [built] masks/approved/ (the tool only opens masks with a folder for each model), so that the export can be opened by this tool or given to a training script | | yes | |

A starting point only sets the ticks; the person can change them. "To train a model" takes accepted masks and offers one more tick: "Only those a person checked".

The raw masks look black in a picture viewer because their values are 1 to 4. That stays, as software needs it. Who wants to see them takes "To look at".

## What it looks like on disk
`results/exports/2026-12-16 1402/`, or the same as one zip from the button:
- `README.txt`: four lines for a person. What, which window, how many, what is not in it.
- `export.json`: the same for a program, with the window, the judge and its version, the mode, the object, the class numbers, and the counts.
- One folder or table for each part.

It is written somewhere else first and put in place when complete. A full disk leaves no half export. An export is never changed afterwards; deleting one is the person's business and breaks nothing.

## On the page
"Export" leads to a page of its own (the picture) in place of the menu. Left: which images, what. Right: the count, the size and one button, live as the choices change. Below: earlier exports, each with "Open". Nothing to export: says so, and why. `approved/` is named once, for people who want their software to follow: "Always up to date: results/approved".

## Command line
`maskcheck export FOLDER`, with `--since last` (the rule above chooses), `--since 2026-12-16`, `--until`, `--all`, `--what masks,decisions,ranking,error-maps,pictures,images`, `--to DIR`, `--json`. `run --error-maps` goes on working. The public demo: the same page, as a zip, without the list of earlier ones if it cannot keep them.

## Not built
Exports on a timer, uploads to a cloud, more file formats, editing an export. A lab that wants a steady stream has the live folder and the messages.
