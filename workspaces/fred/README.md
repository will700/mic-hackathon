# Fred's workspace

Only Fred and Fred's Claude write here. Everyone can read it. Rules: `CLAUDE.md`, "Workspaces".

## What's here

Results for the first two folders: `docs/notes/2026-12-15-fred-smallest-set-and-standalone.md`. Each script says at the top how to run it.

- `smallest-set/` (first pass done 15 Dec): which 1 to 3 checks together best pick the proofread lamella mask, plus filter-then-pick and a resolution test.
- `standalone/` (first pass done 15 Dec): grading one lamella mask alone. Levelling, brightness matching, per-material scores, shape rules
  (`shape_rules.py`, the most promising) and pictures of the models' biggest mistakes (`failure_gallery_*.png`).
  Also `error_maps.py` (marks weak borders from one mask alone; pictures `error_map_step_*.png`) and `priorities.py` (which mistakes are
  biggest and which checks miss them).
  `physics_only.py`: how far physical rules alone get (40%, against 61% for image fit).
- `failures/` (16 Dec, ongoing): where judge version 5 does not pick the proofread lamella mask, a viewer for those images, and fixes tried.
  Uses Fred's own look and check halves. Results: `docs/notes/2026-12-16-fred-lamella-failures.md`.
- `visual-puzzles/` (16 Dec, ready): zero-jargon blind A/B visual puzzle site (`build_puzzles.py` -> self-contained `site/index.html`, git-ignored)
  covering the 10 remaining milling sequences (12 mysteries) where Judge v6 still misses on Fred's `look` half, for Human+AI clue discovery and real blind human validation.
- `fewer-masks/` (16 Dec): does the ranking hold with only 2 to 3 masks? Agreement against each mask's own score, every group size, on the
  labelled 3D volumes and the lamella look half. Results: "Proposal" in `docs/notes/2026-12-16-fred-lamella-failures.md`.
  Run: `python pairs_3d.py <main checkout>/data`, then `python subsets_3d.py`; `subsets_lamella.py` needs the `failures/` viewer files.
- `co2/` (17 Dec): `tally_tokens.py` counts the Claude Code tokens one machine spent on this project and turns them into kWh and kg CO2e.
  Run on Fred's laptop; Yoel and Will still to run it. The estimate for the whole project: `docs/notes/2026-12-17-ai-co2-estimate.md`.
- `branding/` (17 Dec): YouTube banner for Grounded. `grounded-youtube-banner-2560x1440.png` is the chosen one (option 3, "verdict strip", tiles only, no centre band:
  60 different lamella, vesicle and placenta images, none repeated, all challenge data: explorer figures in `shared/explorer/web/results/`
  and lamella thumbnails in `workspaces/yoel/mockup/app/results/`). Tile border colours are
  decorative, not real verdicts. `banners.html` shows all five options; re-export with headless Edge/Chrome on `banner-3-export.html`
  at 2560 x 1440. Images are CC BY 4.0 challenge data: credit them in the video description.
  `palette.html` (PNG: `grounded-palette.png`, 2000 x 2100): the Grounded palette for the video and pages. Logo strata Canopy `#3b5029`, Moss `#5d7c38`, Ochre `#bf882c`, Clay `#8a5c30`, Bedrock `#402a19`;
  Ink `#1a1a18`, Paper `#f7f5ef`, Stage `#0b0b0c` (app image background); verdicts Accept `#4f8a3a`, Review `#d9a12b`, Reject `#c0452f`. Mostly Ink and Paper, Ochre as the one accent.
  `web-palette.html` (PNG: `grounded-web-palette.png`): faint warm backgrounds to replace white on the website. Surface `#fbfaf6`, Page `#f7f5ef`, Fill `#f0ede4`, Line `#e4dfd3`; section tints Canopy `#e8ede1`, Moss `#eef2e6`, Ochre `#f8f0de`, Clay `#f4ece3`; verdict tints `#e9f2e4` / `#faf1dc` / `#f8e6e1`; caption grey `#66625a` (the app's `#707070` drops below 4.5:1 on the tints). Not applied: `shared/app/` is Yoel's.
- `writeup/` (17 Dec, draft): the two-page summary for the submission form as a PDF, `summary.pdf`, for Giorgia and Will to correct. Start with its `README.md`.
- `submission/` (17 Dec): `build_on_windows.py` runs the public build (`workspaces/yoel/public/build.py`) on Windows, where it otherwise stops. What we hand in and what is left: `docs/notes/2026-12-17-final-submission-ticklist.md`.
- `video/` (17 Dec, in progress): the video edit as one HyperFrames project. Placeholder cards for every section, words read from `docs/notes/2026-12-17-video-script.md` and timed at speaking pace; `node build.mjs`, then `hyperframes render`. Current times in `video/TIMINGS.md`. Its README says how to swap a card for real footage.
- `overnight-plan-amendments.md`: Fred's additions to the overnight plan (look at the images every round, and where to look first).
- `request-for-will-per-class.md`: request for Will to check the lamella masks one material at a time (done by Will).
