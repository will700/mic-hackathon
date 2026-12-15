# Overnight, 15 to 16 Dec: turn the mock-up into the real app

_2026-12-15, Yoel with Claude. Status: **proposed, waiting for Yoel's go.** Separate from the science run
(`docs/notes/2026-12-15-overnight-plan.md`), which builds the judge on Will's workstation. This runs on Yoel's laptop and touches only
`shared/app/` and `workspaces/yoel/`. The design and all formats: `docs/notes/2026-12-15-product-system-design.md`._

**By 08:30:** one command opens a real folder, judges it, and shows the inbox we agreed on. It also works as a lab would use it.

## In order. Each step works on its own before the next one starts

| # | Build | Done when |
|---|---|---|
| 1 | **Open a folder.** Readers for the plain folder and our three datasets, flags, the results folder, resume after a stop | All 132 lamella dev images and 2 volumes of each 3D set run from the raw files. Stopping half-way and starting again gives the same result |
| 2 | **A first real judge** from rules already measured: agreement, loose pieces, and Will's thin-border edges for one mask | It passes `shared/interface/judgement.py`. Its scores are compared with the true answers and reported, good or bad |
| 3 | **The app on real results,** live while it runs, with answers saved to disk | The whole mock-up flow works on step 1's output, and survives a restart |
| 4 | **One-command install and a small sample** | Works from a clean folder on this laptop with no other setup |
| 5 | **Plug into a lab:** send a case by web call, get the decision at the lab's own address | Tested with a receiver that is down, slow, and then back |
| 6 | **Document the formats,** each with a copy-and-paste example and a 20-line example receiver | A fresh agent integrates using only the document |
| 7 | **The pretend lab** for the video: image, "segment again", better mask, accepted | Runs on its own in under a minute, labelled as a simulation |

## If there is time, in this order

8. **For the person who builds the models:** where does each model go wrong, by material. Uses Fred and Will's per-material result.
9. **Flick between two masks** with one key, in the same spot.
10. **The public demo,** built and tested but **not published.**
11. **A first cut of the two-minute video's screen recording.**

## How it is run

- One Claude oversees. It gives each step to a builder, then has a different agent test it without seeing the builder's reasoning.
- A cold walkthrough by a fresh "first-time user" after steps 3 and 5, as on 15 Dec.
- Push after every step that passes. `STATE.md` next to this file says what is done, so a new session can take over.
- In the morning: a short report at the top of this file with what works, what does not, and what needs a decision.
- The overnight judge replaces step 2 as soon as it exists. Both follow the same format.

## Not tonight

Nothing is published, posted or sent. No name is chosen. No change to the judge's format, Will's files, the holdout images or the
mock-up that the team is looking at. No 3D viewer, mask editing, accounts, charts or extra settings.

## Needs from Yoel before bed

- A yes.
- The laptop plugged in, lid open and online. Other heavy work on it closed.
