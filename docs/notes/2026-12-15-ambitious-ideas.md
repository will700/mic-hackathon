# Ambitious ideas to lift the submission

_2026-12-15, Will with Claude. Source: Will asked for brave, high-agency ideas; ranked against the judging notes
(`2026-11-30-event-rules-judging-past-winners.md`), the design (`2026-12-15-deliverable-hld-proposal.md`,
`2026-12-15-product-system-design.md`) and our results so far. Status: proposal for the 16 Dec 09:00 check-in, nothing
agreed or started._

**Audit, 15 Dec 22:00 (Will with Claude):** The repair figures (vote 17.5%, judge 40.9%, oracle 8.6%) contain the truth. With the three models only, the vote gives a 2.6-point gain (27.2% against 29.8%). The holdout is no longer blind for image fit, so a guarantee "checked once on the holdout" is not a clean test. Details: `2026-12-15-findings-audit.md`.

Seven ideas, ranked by gain against cost, plus an eighth already in the overnight plan. Two sections added later: testing on other kinds of
segmentation, and people to contact. What judges reward is domain
understanding, physical meaning, robustness and a closed loop. Our weak points are that the 3D candidates look like damaged
copies, that the lamella masks are 99% identical, and that the best signal differs between datasets.

## The ideas

| # | Idea | Why it helps | Cost | Risk |
|---|---|---|---|---|
| 1 | **Real model mistakes on 3D.** Already Track 1 of `2026-12-15-overnight-plan.md` (train on the vote, predict other volumes). Worth adding off-the-shelf models with no training: micro-sam / SAM2, MemBrain-seg for vesicle membranes, and volume-segmantics at different settings | Fixes our biggest robustness gap: "tested on real model errors, not only the given candidates" | GPU tonight | Low |
| 2 | **Close the loop by repairing, not only flagging.** For each flagged region, use our scores to pick the best candidate (or prompt SAM at the flag) and build a better mask | Lamella disputed pixels: best single model 29.7% error, pixel vote 17.5%, best mask picked per patch 8.6% (`2026-12-15-lamella-disagreement-patches.md`). The headline would be "QC-guided repair cuts error from X to Y". Past winners closed a loop | About 1 day | Medium. The call parked this as "not in the brief"; Will thinks it belongs, because it makes Reject an action we can measure |
| 3 | **A guarantee on Accept (conformal risk control).** Calibrate the Accept cut-off on the lamella dev folds so that "of accepted cases at most 5% are bad, with 90% confidence"; check once on the holdout | A wrong Accept is the costly mistake. A statistical guarantee speaks to robustness, and it also settles where the thresholds sit | Half a day | Low |
| 4 | **Timed test with real experts.** 2 or 3 microscopists (Manchester site, the challenge contacts at the Rosalind Franklin Institute) triage about 20 cases by hand and with the tool | "Same errors found in a third of the time": human evidence nobody else will have | A few hours of their time; needs a usable mock-up on 16 Dec | Depends on who is free, so ask early |
| 5 | **Commit our predictions publicly before anyone scores them.** Commit the rankings and verdicts on the unlabelled 3D volumes with a hash before the deadline; invite the organisers to score them | Shows we cannot have tuned on the answers. A confident scientific move | 1 hour once the tool runs | If we are wrong, it is public |
| 6 | **An agent in the microscope loop** (Anthropic's prize "best agent-driven instrument project"). Replay lamella images as a live stream; the agent sends each image to Accept, Review or Reject and issues "re-image" or "re-segment". Its rules go to a readable file and are compiled into a plain program, as the 2025 overall winner did | The only prize category made for a closed loop. Organisers hope for more instrument automation. Decision D7 rejects only a chat interface | About 1 day | Looks like a gimmick unless the scoring underneath is solid |
| 7 | **Image fit from physics.** Predict what the image should look like from the mask (for example the dark double line of a lipid bilayer, about 4 to 5 nm across) and measure the difference; give physics checks in nanometres using the pixel size | The "physics is the gold standard" message from the opening talk | Full simulation is costly; checks in real units are cheap | Medium |
| 8 | **Run it on data nobody gave us,** for example a cryo-ET set with several annotations per tomogram from the CZ cryoET Data Portal | Generality on unseen data: one short slide, big credibility | Half a day including download | Never Zenodo record 21804785 (organisers' ban) |

## Checked against our data (15 Dec, Yoel with Claude)

- **#2, repair: we cannot do it yet.** The 8.6% is a *perfect* pick per patch, made with the answer in hand. Our own judge
  picking per patch is at 40.9%, worse than the plain vote at 17.5% (same note). And the vote is flattered, because the
  corrected mask is one of the four voters. The overnight run measures whether a better judge beats the vote; decide after that.
- **#3, guarantee: 5% bad at 90% confidence is out of reach on lamella.** Images from one milling sequence are nearly the same,
  so dev holds about 42 independent cases. Even if all 42 were accepted and none was bad, we could promise 5.3%. With 22
  accepted and none bad it is 9.9%. With the 15 sequences of the holdout it is 14%. So aim for "at most 10%" and report what the
  data supports. It also holds only for images like ours.
- **#1, #3 and a measurement for #2 are in tonight's plan.** #8 is there as outside data.
- **#7:** checks in nanometres work on lamella. The vesicle and placenta files carry no voxel size.
- **#4, #5 and #6** are for the 09:00 check-in.

## Test on other kinds of segmentation, not only microscopy like ours

_16 Dec: Yoel proposes this for everyone now. What already carries over, and what the judge needs first: `2026-12-16-judge-for-any-object.md`._

_Added 15 Dec (Will with Claude). Not agreed._ Track 1 of the overnight plan already lists outside data that looks like ours
(vesicles, a branching tree, mitochondria). This goes further: run the same tool on segmentation problems we never designed
for. If it still ranks masks and spots bad ones there, the claim changes from "a QC tool for these three datasets" to "a QC
tool for segmentation". That fits "generality" and "robustness" in the judging (event note).

**What makes a test set useful:** several masks per image *and* a true answer. Either the set already has several human
annotations, or it has one true answer and we make the candidates by running public models on it.

| Kind | Example sets (not checked: licence, size, download) | Candidates from | What it tests |
|---|---|---|---|
| Several human annotators | LIDC-IDRI (lung CT nodules, up to 4 radiologists each); QUBIQ (MICCAI challenge, several tasks with several raters) | The annotators | Does agreement behave the same when the candidates are people, not models? |
| Light-microscopy nuclei | Data Science Bowl 2018 nuclei; the Cellpose datasets | Cellpose, StarDist, micro-sam, Otsu thresholding | A different microscope and many small objects per image |
| Electron microscopy organelles | EPFL (Lucchi) mitochondria; MitoEM 2.0 (already in track 1) | Small U-Nets, micro-sam | The closest outside case to ours |
| Histology | GlaS (gland segmentation) | Public models, thresholding | Colour images, tissue, like placenta |
| Cryo-ET with several sources | CZ cryoET Data Portal: some tomograms have annotations from more than one source | The portal's own annotations | Real disagreement between tools on cryo-ET |

- **What carries over without change:** agreement, and the image-fit *question*. **What needs new numbers:** physics (normal
  ranges per object). Showing that a new object needs only a new set of ranges is itself the "pluggable physics" result.
- **Headline if it works:** "unchanged on N kinds of segmentation, from lung CT to nuclei". If it fails somewhere, say where
  and why: that is domain knowledge too.
- **Compute:** a stretch goal, so per Will's rule it goes to CSF3 or a teammate's laptop, not the workstation
  (`2026-12-15-csf3-for-the-team.md`). The 2D sets are small enough for a laptop.
- **Rules:** never Zenodo 21804785; check each licence; first make sure none of the images are ours.

## People to contact (real-world moves)

_Added 15 Dec (Will with Claude). Not agreed. Every contact is outward-facing, so the team agrees each one before it is
sent. Personal contact details stay out of the repo._

| # | Who | Ask | Why it could win | When |
|---|---|---|---|---|
| A | **The challenge setters (Rosalind Franklin Institute)** | Run our one-command tool on their **169 hidden lamella images** and tell us the score before the deadline. In the same email: a 20-minute call, "find the human-corrected mask or the best one?", a one-line quote for the video, any real failed segmentations they have | The only truly held-out number anyone will have; the setter's own words in the video | Email tonight, lands in the UK morning |
| B | **volume-segmantics maintainers** (the setters' own tool, probably what made the 3D candidates) | Which settings made the candidates? Offer our checker as a quality step after segmentation, as a draft pull request | "Runs inside the setters' own tool": an adoption story | With A |
| C | **Experts in Manchester:** the Maternal and Fetal Health Research Centre at St Mary's (placenta), cryo-EM and synapse people on campus, Will's microscopy colleagues, and the hackathon room itself | 5 to 15 minutes each: triage cases with and without the tool, timed (idea #4); for placenta, "is the label the villous tissue?" | Human evidence nobody else has; settles an open question | 16 Dec, with Yoel's mock-up |
| D | **The organisers' lab (UTK)**, whose "Beyond Hackathon" page offers projects on Python-controlled microscopes | Our checker as the judging step in their automated loop, from January | Turns "imagine it in a lab" into a planned follow-on; matches their hope for instrument automation | After the 09:00 check-in |
| E | **Other hackathon teams** doing segmentation | "Send us your masks and we will score them" (hackathon Slack) | Generality on outside work, plus goodwill for the popular-vote poster | 16 Dec |
| F | **Authors of MemBrain-seg and CryoVesNet** | Their models' known failure modes; tell them we use their outputs as realistic mistakes | Experts' failure lists are domain knowledge | With track 1 |
| G | **A short benchmark paper with the setters** ("label-free segmentation QC on three modalities") | Propose it | Shows the work goes on; the organisers say 2027 is for paper writing | In the email for A, or after |
| H | **Valency** | Tell them we use their tool for the literature review | They judge their own prize | Any time |
| I | **NanORange author** (2025 winner, cryo-TEM vesicles with human review) | Compare with or reuse their pipeline | A link to a past winner | Any time |
| J | **A public post with a "try it" link** once the demo is live | Count how many microscopists try it | "Tried by 30 microscopists" beats an internal number | 17 Dec |

**Suggested first three:** A and B together tonight, C on 16 Dec with the mock-up, D after the check-in.

## Suggested order (Will's Claude, not agreed)

- **Tonight:** off-the-shelf 3D models into Track 1 (#1), and conformal Accept on lamella (#3). Both are cheap, low risk, and fix
  real weaknesses.
- **16 Dec:** repair as the headline (#2), and book the expert timing test (#4).
- **17 Dec:** pre-register predictions (#5), an hour of polish before the deadline.
- **Only with a free person-day:** the agent loop for the agent prize (#6).

#2, #4 and #6 change direction or mean contacting people outside the team, so they need the team's OK.

## What a domain expert would add (15 Dec, late; Will with Claude)

_Not agreed. Checked by `git grep` that none of these is already in the notes or the overnight plan._

| # | Idea | Why an expert would do it | Cost |
|---|---|---|---|
| E1 | **Fitness for purpose.** Score each candidate by the error in the number the mask is used for: lamella width and top-edge position in nm (when to stop milling); vesicle count, diameter and distance to the membrane; placenta villous volume fraction and surface area | Experts judge a mask by whether it changes the answer, not by Dice. Gives the physics pillar real units and a headline judges understand | Hours, CPU; truth exists for scoring |
| E2 | **Tolerance set by human uncertainty.** Surface Dice at a tolerance τ ([Nikolov et al. 2021](https://arxiv.org/abs/1809.04430)), τ = how far two careful people disagree (a few px on lamella, one bilayer on vesicles). Measure how much lamella candidate disagreement sits inside τ | The lamella masks are 99% identical; if most differences are within label noise, "find the corrected mask" is partly unwinnable and we should say so. Re-annotating 5 lamella images by hand gives the floor | 1 to 2 hours |
| E3 | **Consistency along the milling sequence.** Frames of one sequence change slowly and in one direction (the lamella thins, the cap stays). Register neighbouring frames and score a mask by how much it jumps | Works with one mask, uses the time series microscopists see; different from the judge router, which reuses one checked frame | Half a day |
| E4 | **Average before judging (cryo-ET).** Take the intensity profile normal to each vesicle's mask surface and average over the surface or over all vesicles. A right mask gives a sharp bilayer double dip at the edge; too thick, thin or shifted blurs or moves it | Raw tomograms are too noisy for per-voxel image fit (0.34); averaging is how the field beats noise. Aims at exactly how the vesicle candidates differ (membrane thickness), which the CNN misses | Hours, CPU |
| E5 | **Respect the missing wedge.** Denoise first (pretrained Topaz-denoise 3D or similar) and judge xy and z separately: masks are expected to be unsure at vesicle tops and bottoms, so do not reward or punish there | A tomography expert would distrust any z-direction score that ignores the wedge | Hours, GPU for denoising |
| E6 | **Shortcut audit.** The lamella truth is a model mask that a person edited. Check that image fit is not winning by spotting edit traces (straight brush strokes, polygon corners, smoother borders) rather than quality | If it is, the 59% is a benchmark artefact; judges with annotation experience will ask | 1 hour |

**Suggested first:** E4 and E1 (cheap, aimed at our weakest results), then E6 before quoting the lamella number again.
