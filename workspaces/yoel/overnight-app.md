# Overnight, 15 to 16 Dec: the app around the judge

_2026-12-15, Yoel with Claude. Status: **running, approved by Yoel.** Separate from the science run
(`docs/notes/2026-12-15-overnight-plan.md`), which works out the pillars. This runs on Yoel's laptop and touches only `shared/app/` and
`workspaces/yoel/`. The design and all formats: `docs/notes/2026-12-15-product-system-design.md`._

**By 08:30:** everything around the judge works on a real folder, so the real judge can be dropped in when the pillars are decided.

**There is no real judge tonight** (Yoel, 15 Dec). The pillars are not built, so there are no real scores. The app uses a placeholder judge, every
screen and file says so, and nobody tunes it, measures it or quotes it. It exists only so that the rest can be built and tested.

## Steps. Each one works before the next starts

| # | Build | Done when |
|---|---|---|
| 1 | **Open a real folder.** Read the plain folder of images and masks (and our three datasets), run the placeholder judge, write the results folder, show it in the app while it runs, and save the person's answers to disk | The raw lamella dev images and one volume of each 3D set go through, from files to screen. Stopping half-way and starting again loses nothing. A broken file goes to a person. A stalled or failed run says so |
| 2 | **One-command install,** with a small sample and the tour on it | Works from an empty folder on this laptop |
| 3 | **The lab webhook:** send a case by web call, get the decision at the lab's own address | Tested with a receiver that is down, slow, and then back |
| 4 | **The docs:** markdown in the repository, shown as a docs section in the app. List of pages on the left, examples with a copy button, next and previous. Quick start, your folder, reading the results, sending a case, receiving decisions, writing your own judge, what the tool cannot do | A fresh agent connects to the tool, and plugs in a judge of its own, using only these pages |

**Do not build around three pillars** (Yoel, 15 Dec, 22:15). They may be replaced in the morning. Keep the judge's format as it is tonight, but let every screen, file and
docs page show whatever reasons it is given, in a list: any number, any names. Why: `docs/notes/2026-12-15-judge-design-decision.md`.

## Held until the pillars exist

- The real judge, and anything that shows or measures real results.
- The pretend lab for the video. It needs real decisions to mean anything.
- Where each model goes wrong (Will's `workspaces/will/conditions/model_report.py`). Yoel has not decided.

## How it is run

- One Claude oversees. A builder does a step, then a different agent tests it without seeing the builder's reasoning.
- Push after every step that passes. The log below says what is done, so a new session can take over.
- Nothing is published, posted or sent. No name is chosen. No change to the judge's format, Will's files, the holdout images or
  `workspaces/yoel/mockup/`, which the team is looking at.
- In the morning: a short report at the top of this file with what works, what does not and what needs a decision.

## Log

- 15 Dec, 22:10: started step 1.
- 15 Dec, 22:57: step 1 is built and its own checks pass (`uv run shared/app/test_app.py`). A separate agent is now trying to break it. Step 2 starts after its
  problems are fixed. In step 2, the tour must move to a bundled sample: today it runs on the person's own images and saves the tour's answers as real ones.
- 15 Dec, 23:40: the tester found 20 problems in step 1. The worst: a running command could wipe a decision made on the page out of `decisions.csv`, a case that could not be
  read could never be settled, and changed files dropped a decision in silence. All fixed and covered by the checks, except these, left on purpose: no time limit for a judge that
  hangs (it is reported after a minute), and "New run" is hidden on a phone. New rule: if files change after a person decided, the case goes back to that person.
- 15 Dec, 23:40: started step 2.
- 15 Dec, 23:57: step 2 is built: one command installs and starts the app, sample images come with it, and the tour runs on those and never on the person's own folder. Its checks pass.
  Next: a separate agent tests it. The code moved from `shared/app/engine` to `shared/app/mask_inbox`.
- 16 Dec, 00:15: step 2 installed by the overseer from scratch in an empty folder: works. The first start was slow (about 20 s to the judged sample, now 10 s: one function loaded
  half of SciPy). A separate agent tests step 2 while step 3 is built. Design of step 3: one command, `serve`, with the inbox, the watched folder and `POST /cases` together. A
  posted case is saved into the watched folder, so there is one way in. Messages are worked out from the results folder, so none is lost when the tool stops.
- 16 Dec, 00:35: step 2 tested as a first-time user. The main fixes: a button could save an answer for a place the person never saw (now only places on screen), the tour threw people
  out at its end, and on a phone the next step was off the screen. Also: "image" instead of "case" everywhere on the page, the tour card no longer covers what it asks about. Left on
  purpose: noise in the terminal when Ctrl-C comes in the first half second, and two windows taking the tour at once.
- 16 Dec, 00:35: step 3 is built: `maskcheck serve`. Checked with real `curl` and a receiver that was down, slow, broken and then back, and with ten rounds of `kill -9` under load.
  Also fixed: undo of a second decision, after files had changed, gave the case to the tool instead of back to the person. Next: a separate agent tests it.
- 16 Dec, 00:55: step 4 is built: eight pages in `shared/app/mask_inbox/docs`, and a Docs section in the app that opens in its own tab. `test_app.py` follows every page in an empty folder
  and runs its code blocks as printed, so the docs fail the checks when the tool changes. Writing them showed gaps in the tool, now closed: `check-judge` (nobody could check a judge without
  the repository), `sample` (the examples had no images to run on), the folder name of the accepted mask in `decisions.csv` (it gave only a number), and a judge's error and its `print` now
  reach the terminal. Next: a fresh agent connects its own software and a judge of its own, with nothing but these pages.
- 16 Dec, 01:05: step 3 checked by the overseer with its own receiver, works. Step 4 (docs) is built. Two separate agents now test: the lab connection, and whether the docs are enough
  on their own. Will's overnight Claude wrote a candidate judge in our format; it plugs in without changes (fit and speed only, see "Open questions" in `AGENTS.md`). It is **not** in the app.
- 16 Dec, 01:25: the tester of step 3 said no, do not let a microscope act on this yet: six ways to send a wrong or outdated Accept. Killing it never lost anything. Fixed with three
  rules: the tool never accepts a mask a person turned down or found a mistake in; a new image with the masks of the old one goes to a person; the lab only hears the newest decision.
  Also new: a refused message holds up only its own image, a failed run starts again by itself, each message says which files it is about, and the lab can ask for a decision
  (`GET /cases/<name>`). All are permanent checks now (`test_never_a_wrong_accept`).
- 16 Dec, 01:25: the docs test passed: a microscopist, a lab's engineer and a researcher, played by an agent with only the pages, all got there. Their 13 findings are fixed, apart from
  two wordings in the judge's checker (`shared/interface/judgement.py`, not ours to change tonight).
