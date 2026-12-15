# Ramp-up cheat sheet: glossary, the four early choices, and who can answer what

_2026-12-15, Yoel, with Claude. Source: the Learn tab of the explorer (`shared/explorer/web/learn.json`, live at
https://seg-explorer.vercel.app/#/learn), built from the notes in this folder, the files in `data/` and the papers
listed at the bottom. Status: written for a reader with no background; lines marked `[?]` are not confirmed._

The words, the four early choices with their trade-offs (all made on 15 Dec), and the open questions, in one page.

Numbers and lists live in their own notes and are only linked here: the brief and file formats
(`2026-12-15-challenge-1.8-brief-and-data.md`), lamella numbers (`2026-12-15-lamella-first-numbers.md`), vesicle
numbers (`2026-12-15-vesicle-first-numbers.md`), placenta first look (`2026-12-15-placenta-first-look.md`), the 40
methods (`2026-12-15-label-free-evaluation-techniques.md`), rules and judging
(`2026-11-30-event-rules-judging-past-winners.md`).

## A correction to our lamella story

The models do not agree with each other more than with the proofread label; the pair numbers and what it means
are in `2026-12-15-lamella-first-numbers.md`, "Correction".

## Glossary

The glossary (51 terms, one line each) lives in one place: the "Cheat sheet" page of the Learn tab at
https://seg-explorer.vercel.app/#/learn/cheat-sheet, stored in `shared/explorer/web/learn.json` under `glossary`.
Edit it there.

## The four early choices and their trade-offs

_Updated 2026-12-15 (Yoel): the team settled all four on the 15 Dec calls; see `docs/decisions.md` ("Product direction
for 1.8" and "Who does what") and `2026-12-15-deliverable-hld-proposal.md`, section 4, for scoring. The tables stay as
the record of the trade-offs, and the Learn tab's drill still uses them._

**1. Which dataset first?**

| Option | For | Against |
|---|---|---|
| Lamella | Every guess can be checked; it has the hidden test; 2D is fast | Candidates differ in under 1% of pixels; a 2D method may not carry to 3D |
| Vesicles | Clear physics (round shells of one size); agreement tracks the score | 5 answers; candidates may be damaged copies of the answer |
| Placenta | One simple rule (a connected tree) | 2 answers; 512 MB per volume; duplicate candidate files |
| All three at once | Each set is hard in a different way; we are four | Three half-built parts and no checked result |

**2. What is our angle?** Option 1 was Will's proposal of 15 Dec and is the base of the agreed design.

| Option | For | Against |
|---|---|---|
| Physical checks per dataset, plus agreement | Readable; fits the judging; ends in accept, review or reject | Near-perfect candidates all pass the rules |
| One trained score predictor | Uses the 169 lamella answers; shows which cheap scores carry signal | Lamella only; a black box unless its inputs are physical |
| Smarter agreement models | Agreement does track the score on vesicles | Shared mistakes undermine 9 of the 40 surveyed methods |
| An outside judge model | A cheap spot check | Chat-style entries were crowded in 2025; too slow for 3D |

These combine: physical and picture-based scores can be the inputs of a predictor trained on lamella.

**3. How do we score ourselves?**

| Option | For | Against |
|---|---|---|
| Hit rate at finding the proofread label | Exactly the organisers' lamella task | Coarse; says nothing about error maps |
| How well our score tracks true IoU | Matches "scores segmentations on likely accuracy" | Models' true scores are close, little spread to track |
| Errors caught per % reviewed (Will's proposal) | Measures the review plan the brief asks for | Needs a definition of an error and of a review budget |
| Ranking on the 7 answered 3D cases | The only check in 3D | A spot check, useless for tuning |

Whichever: fix the method before looking, hold out whole pictures, report luck beside our number.

**4. Who does what?**

| Option | For | Against |
|---|---|---|
| One person per dataset, one on scoring and submission | Clear ownership | Three methods that share nothing |
| By kind of evidence, across all datasets | One method on three datasets: a stronger story | Needs a shared data format on day 1 |
| Everyone on lamella first, then split | A checked result early | 3D work starts late |
| Two pairs: lamella, and the 3D sets | Pairs catch each other's mistakes | Nobody owns the write-up |

## Open questions and who can answer

In addition to the ones under "Open questions" in `AGENTS.md`.

| Who | Question |
|---|---|
| Organisers | Are the vesicle and placenta candidates real model outputs, or copies of the answer with damage applied? |
| Organisers | Was the proofread lamella label made by correcting one of the three models' outputs? (Model 1 matches it in 99.67% of pixels) |
| Organisers | How is the hidden lamella test scored: picking the proofread label, or a score per label? |
| Organisers | In placenta, is the label the villous tissue and the rest the mother's blood space? |
| Will | What is "vacuum" in a lamella picture? Are the layout rules right (one slab, vacuum above and below, platinum on the front edge)? |
| Will | Do the 28 lamella pictures stored in 16-bit come from another detector or session? |
| Will | Voxel size of the tomograms. If they are the source paper's 15.84 Å per pixel, 26 pixels is 41 nm, close to its 45 nm vesicles `[?]`. Why only 13 slices: slice spacing or missing wedge? |
| Will or Giorgia | Expected vesicle size range (the source paper: 45.4 ± 2.2 nm, measured with the membrane) |

## Background sources

Read on 15 Dec 2026, in full unless noted.

- Lamella and milling: [Lam and Villa 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8836527/) (why under 400 nm,
  what the platinum is for); [Glen et al. 2026](https://doi.org/10.64898/2026.09.20.752565) (abstract only: the
  segmentation decides whether to keep thinning); the dataset record, https://zenodo.org/records/24786597.
- SEM pictures: [Wikipedia](https://en.wikipedia.org/wiki/Scanning_electron_microscope), introduction only `[?]` Will.
- Tomography, noise and the missing wedge: [Pyle and Zanetti 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8133831/).
- Vesicle data source and vesicle size: [Glynn et al. 2025](https://doi.org/10.1016/j.crmeth.2025.101080) (mouse
  hippocampus, tilt ±60° in 3° steps, U-Net trained on 22 tomograms, vesicles 45.4 ± 2.2 nm).
- Placenta: [Tun et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8169212/) (synchrotron micro-CT at Diamond,
  0.81 µm pixels); [Jensen and Chernyavsky 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC7615669/) (villous trees
  and the intervillous space); the archive our crops come from, https://doi.org/10.6019/S-BIAD4303 (description only).
- IoU and Dice: [Taha and Hanbury 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4533825/);
  [Maier-Hein et al. 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11182665/) (Dice misleads on small structures).
- Not confirmed: the often-quoted vesicle size of about 40 nm from Takamori et al. 2006 (only the abstract was
  opened, and it gives no number). Placenta piece counts per candidate come from `shared/explorer/prep/learn.py`,
  run on WL019 and WL011 only.
