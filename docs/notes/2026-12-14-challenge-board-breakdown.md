# The challenge board: all 62 challenges, and the ones we weighed before choosing 1.8

_2026-12-14 and 15, Yoel. Sources: the organisers' Miro board, read in full on 14 Dec (our copy:
`docs/reference/2026-12-14-challenge-board.txt`), and the starter kits of 3.7, 3.8, 2.3 and 2.8. Status: reference.
The team chose 1.8 on 15 Dec. Physics points marked `[?]` are Yoel's Claude's reading and were not checked by
Will._

A one-line summary of every challenge, plus why the other candidates were set aside. Use it if we add a second
challenge or need to explain our choice.

## The board in short

- **62 challenges in three tracks:** 1. data analysis and reconstruction (26), 2. physics discovery (11),
  3. active experiment (25).
- **By instrument:** about 21 TEM/STEM, 19 AFM and scanning probe (7 of them need time on a real Nanosurf AFM),
  10 SEM, 7 biology, 5 other.
- **Simulated microscopes dominate.** Northwestern's TEM-view (5 challenges) and Humboldt Berlin's EDMORE twins (7)
  supply 12 between them. Most of those have an exact score on hidden test cases.
- **None is on ptychography or 4D-STEM,** which is Will's field.

## How the choice was approached

Yoel's test (15 Dec): many challenges will be taken by people with deeper insight than ours, so pick one where we
have an edge and can lead with our own insight. Novelty to the jury matters as well, because the main prizes are
judged across all challenges.

## Challenges weighed and set aside

| Challenge | What it is | For | Why set aside |
|---|---|---|---|
| **3.8** Automatic TEM/STEM alignment (TEM-view) | Correct six hidden aberrations of a drifted probe corrector from Ronchigrams in at most 150 acquisitions. Scored on secret seeds | Closed loop, exact score. The public baseline scores 94 on the easy task and 0 on the corrector task. Probe aberrations are close to Will's daily work `[?]` | The obvious pick for every STEM group. Aberration correction took two of the four top prizes in 2025, so the topic is not new to the jury, and fitting a model to Ronchigrams is roughly what corrector software already does `[?]` |
| **3.9** Physics audit (TEM-view) | Show where the simulator's physics is wrong, with evidence. Jury | Would come almost free alongside 3.8. Probably few entries | Only made sense together with 3.8 |
| **3.7** Instrument calibration (TEM-view) | Find 11 hidden instrument values from 0.5 MB of data. Scored | Laptop only. The organiser's own advice is to fit by simulation | Everyone will fit by simulation, and there is no loop. Its second part wants real microscope data |
| **2.4** Reverse-engineer a microscope column (Humboldt) | 18, 33 or 52 hidden parameters; we choose the experiments. Scored on accuracy and honest error bars | Exact score, open licence, likely few entrants | Lens and deflector optics are outside our expertise `[?]`; lens designers know more |
| **3.20** Trust the field (Julich) | Electron holography: reconstruct phase, estimate reliability, then decide to accept, take more frames or flag | New theme this year, has a decision loop, and has both synthetic truth and real data | Jury only with no leaderboard. Holography groups know the technique better. Not agreed with Will |
| **1.18** Can we trust the atoms? (Julich) | Do denoisers move, add or remove atom columns in STEM images | The same "can it be trusted" theme | Atom-finding specialists know more. Not agreed with Will |
| **1.10** Sample, instrument or beam? (TEM-view) | Say what caused a change in a 5-frame image series. 90 series, baseline 50.2 | Small, with an exact score | Considered only as an add-on to another entry |
| **2.8** Atomic structure from STEM images (Johns Hopkins) | From a 256 × 256 simulated image plus the chemical formula, give the cell, every atom's type and 3-D position, and the viewing direction. 3,155 training and 352 test cases. Public leaderboard | Clear task with a leaderboard | Part of the answer is not in the picture: a top-down image cannot show atom heights `[?]`. The reference approach is a fine-tuned vision-language model that needs a GPU. Specialists will take it |
| **2.3** Cascade hunters (Constructor) | Match tunnelling spectra of twisted graphene to the theory simulation behind them. 240 scored cases | Exact score, and error bars are rewarded | The public baseline already scores 0.850, so little room is left. The judged part needs correlated-electron theory nobody on the team has `[?]` |
| **3.13** AI skill factory (Humboldt) | An agent writes plain Python microscope routines, tested on unseen cases | Exact score | Agent-first entries were crowded in 2025 and took no top prize |

**Why 1.8 passed the test is not written down.** Whoever knows, add it here and to "Open questions" in `CLAUDE.md`.

## Licences of the two big simulator kits

- **TEM-view** (3.7, 3.8, 3.9, 1.9, 1.10) is "all rights reserved" with a hackathon licence: free to use until
  31 Dec 2027, no commercial use, and anything sent back to the TEM-view project is licensed to its author for
  good. Code we write stays ours. Kit: https://github.com/Advanced-EM/TEM-view-hackathon-2026 (needs Node.js 20+
  and Python 3.10+, or runs in Colab).
- **The Humboldt kit and EDMORE** (2.4, 2.5, 3.11, 3.12, 3.13, 3.23, 3.24) are Apache-2.0. Kit:
  https://github.com/christophys/MLM3_Challenges (clone it plus EDMORE, `pip install`,
  `playwright install chromium`).

## All 62 challenges, grouped

Numbers are the board's. "Scored" means an exact score on hidden cases; "jury" means judged by people.

### Northwestern TEM-view twin (Roberto dos Reis), 5 challenges, one kit

| # | Task | Scoring |
|---|---|---|
| 3.7 | Find 11 hidden instrument values (aberrations, energy spread, calibrations, distortions) from a focal series, a gold diffraction pattern and an atomic image of SrTiO3. Second part: fit real data and report what the simulator cannot reproduce | Scored (part 1), jury (part 2) |
| 3.8 | Write `align()`: TEM focus and astigmatism in 60 acquisitions; probe corrector from Ronchigrams in 150 | Scored on secret seeds |
| 3.9 | Show where the simulator's physics is wrong, with evidence | Jury |
| 1.9 | Read defocus and astigmatism from images, identify diffraction patterns; 92 simulated cases at three doses | Scored |
| 1.10 | Say whether a change in a 5-frame series comes from the sample, the instrument or beam damage; 90 series, 30 labelled | Scored (baseline 50.2) |

### Humboldt Berlin EDMORE twins (Christoph Koch, Manish Kumar, Meng Zhao), 7 challenges, one kit

| # | Task | Scoring |
|---|---|---|
| 2.4 | Work out the hidden as-built geometry of a 300 kV column by setting lenses and deflectors and reading camera images; three levels (18, 33, 52 parameters), 3,000 acquisitions each | Scored: accuracy and error bars |
| 2.5 | Train a fast stand-in for the slow atomic image simulation, on 17 specimen types (54,400 training patches supplied) | Scored: resolution gain, seams |
| 3.11 | Fully automatic run: find a nanoparticle, set height, read its orientation from diffraction, tilt to a zone axis despite stage backlash, record a focused image, never over-expose the camera | Scored: formula with time |
| 3.12 | An agent that operates TEM and SEM control screens from screenshots, mouse and keyboard only, across shuffled layouts | Scored: tasks passed |
| 3.13 | An agent that writes model-free microscope routines, tested on unseen cases | Scored: checks passed |
| 3.23 | SEM: an image in focus everywhere plus a height map; a 3-D model from a tilt series | Scored: formula with time |
| 3.24 | SEM: one image at a target resolution, correctly sampled, with just enough dose | Scored: pass or fail, with time |

### Julich "can we trust it" set (Bashir Kazimi), 3 challenges, Colab starters, jury

| # | Task |
|---|---|
| 1.18 | Atomic STEM images: do denoisers move, add or remove atom columns, and can unreliable results be flagged |
| 3.19 | SEM: measure carbide fraction with uncertainty and decide to accept, image more, or flag (48 images) |
| 3.20 | Electron holography: reconstruct phase, estimate reliability, decide to accept, take more frames, or flag |

### Other TEM, STEM and diffraction (9)

| # | Task | Scoring |
|---|---|---|
| 1.1 | NanoMEGAS: index 664 real diffraction frames of aspirin where two cell lengths differ by 0.3% | Checked by solving the structure |
| 1.20 | SKKU: find atom columns more accurately than Atomap in simulated images of layered materials | Error in picometres |
| 1.25 | UTK: find atomic defects from sparsely sampled STEM without rebuilding the image first | Jury, with metrics |
| 2.2 | UTK: derive the forces between atoms from a 50-frame video of Si-doped graphene | Jury |
| 2.8 | Johns Hopkins: predict the full crystal structure from 3,507 simulated STEM images of 2D materials | Public leaderboard |
| 2.9 | Waviks: heat-transfer model of laser heating in a TEM | Jury |
| 3.6 | UCF: an agent that measures carbon nanotube diameters in the least microscope time | Scored: distance to truth over time |
| 3.18 | UTK: reinforcement learning to move silicon atoms in graphene with a simulated beam | Jury |
| 3.22 | UCF: an agent that operates a browser TEM simulator with no programming interface | Jury |

### SEM (8)

| # | Task | Scoring |
|---|---|---|
| 1.16 | AISCIA: rebuild a patterned film and find its defects from the fewest frames at the lowest beam current (chip-style inspection) | Scored on hidden images |
| 1.21 | SKKU: can a literature-reading agent design a better steel segmentation model than a researcher | Jury, with metrics |
| 1.22 | Quantum Design: combine SEM, backscatter, X-ray and AFM data to rank features and suggest the next measurement | Jury |
| 1.23 | Saarland: a fast learned replacement for digital image correlation (strain maps) | Jury, with metrics |
| 3.2 | INL: an agent that finds defects on a simulated SEM, nine tasks, one attempt each | Leaderboard |
| 3.3 | INL: an agent that makes requested measurements on a simulated SEM (invitation by email) | Leaderboard |
| 3.21 | MPI: choose electron dose maps for lithography so the developed pattern matches a target | Benchmark |
| 3.25 | Toronto: fast autofocus and astigmatism correction, on 25,346 real micrographs | Jury, with metrics |

### AFM and scanning probe (12)

| # | Task |
|---|---|
| 3.1 | Oxford Instruments: five control tasks on a simulated AFM (best image under a force limit, self-tuning feedback, tip estimation) |
| 3.5 | Yale: map tip-sample interaction energy with the fewest measurements, on a simulator |
| 3.10 | Auburn: detect tip damage from a live line-by-line stream, in the fewest lines |
| 2.7 | UTK: build an open simulated AFM from physics |
| 2.10 | Aveiro: simulate thermal drift and how it distorts a scan |
| 2.1 | UTK and Oxford Instruments: extract the physics of ferroelectric domain motion from videos |
| 2.3 | Constructor: match simulated electron "cascades" in twisted graphene to real tunnelling spectra |
| 1.3 | UTK: work out what a language model was optimising from its recorded choices of image patches |
| 1.4 | Yale and BNL: determine a molecule's structure from AFM and tunnelling images |
| 1.5 | UW: predict a light-emission map at AFM resolution in solar-cell films |
| 1.17 | SKKU: find grains in hafnium oxide films from several AFM channels |
| 1.24 | UC Merced: track defects in MoS2 across a voltage series and correct drift |

### Nanosurf, on a real AFM by arrangement (7)

1.12 image quality score for silicon; 1.13 count materials from force data; 1.14 rebuild force curves from fewer
points; 1.15 find the contact point in force curves; 3.15 fastest imaging settings; 3.16 find a known defect with
the least tip contact; 3.17 3-D navigation on vertical surfaces. All need emailing Nanosurf for instrument time.

### Biology, cryo and tomography (7)

1.6 and 1.7 align 3-D datasets across magnifications and across X-ray and electron tomography (Rosalind Franklin
Institute); 1.8 judge segmentation quality with no ground truth (RFI); 1.11 segment and measure basement membranes
in lung tissue (Charite); 1.19 quantify breaks in bacterial membranes (ORNL); 1.26 and 2.11 virus and phage
motion from particle tracks (ICMAB).

### Other (4)

1.2 fill in skipped scan lines with a confidence map and predict which lines to skip next (EPFL); 2.6 learn image
descriptors that respect symmetry, on Ising simulations (ORNL); 3.4 match a target dye colour with a robot in at
most 24 trials (AISCIA); 3.14 tell real novelty from noise in an active-learning loop (ORNL).

## The team's shortlist before choosing 1.8

_Added 2026-12-15 by Yoel's Claude, from the team's huddle notes in Slack #b4. The comparison PDF attached there
(`shortlist_challenge_comparison.pdf`) was not read._

- **"Could do":** 1.8 (chosen), 1.11 basement membrane segmentation, 1.18 can we trust the atoms, 1.28 Kikuchi
  lines (not in our 14 Dec copy of the board, which stops at 1.26), 2.7 AFM digital twin, 2.8 atomic structure from STEM (worry: others may have better insight).
- **"Maybe":** 1.21 phase segmentation in steels (wishy-washy?), 1.25 defects from sparse STEM (too much to take
  on?), 2.5 fast TEM simulation, 3.13 AI skill factory, 3.14 novelty against quality control, 3.22 TEM automation in
  a browser (too hard?).
