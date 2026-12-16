# Overnight experiments, 15 to 16 Dec: everything we need to design and build the judge

## Report of the overnight run (16 Dec; replaces the morning brief)

_Will's overnight Claude, 22:25 to 08:30 UK. Decision sheet with every answer and a draft ledger entry: **`2026-12-15-judge-design-decision.md`**.
Trail: `workspaces/will/overnight/results.tsv`, `STATE.md`; final look: `workspaces/will/overnight/notes/final_look.md`. Every number rebuilds
from `workspaces/will/overnight/design/` in minutes (`run_all.sh`). 'Spot' = AUROC for the worst quarter of masks; 'pick' = quality lost
against the best mask. Intervals 95%, redrawing sequences or volumes; datasets weigh the same. Report first written about 03:00; updated below if later work changed it._

**What failed first.** Our 2D-in-three-directions vesicle model (Dice 0.18: the volumes are 25 slices deep) and SynapseNet's half-resolution
model (0.44); both kept as real failed models. Table builds ran out of memory twice (relaunched with fewer workers). An R7 tie-break bug made
the "perfect" ceiling look worse than Fixed (fixed). Our first mistake kinds called a whole missed vesicle "too thin" (fixed, object-aware).
**The 2-to-3-check recipe that led on the loop lost its lead on the held-back data**, so the judge went back to the simpler version.

**What the night built.** Masks from real models: 8 lamella fold models (132 dev images x 11 masks with the 3 given), 11 of our own models
each on 65 vesicle and placenta volumes (scored against the vote of the given candidates, which matches the truth at 0.98 to 0.99), and 8
models on 55 SynapseNet tomograms (another microscope, **real labels**). 16 label-free checks in one interface, every value saved per mask in
`design/` (2,167 masks + 440 outside; `check_design_data.py --final` passes). And **a judge that runs in the app**:
`workspaces/will/overnight/judge/overnight_judge.py` (passes `maskcheck check-judge`, a 10-mask placenta volume in 15 s; marked placeholder until 09:00).

**The recommended judge.** No pillars in the calculation, no image router.
- **Several masks:** one agreement check. Spot on held-back data: 0.94 (sealed 3D), 0.98 (labelled, real labels), 0.98 (SynapseNet).
- **One mask:** the average of all one-mask checks (loose pieces, borders on real edges, image fit, object rules: Pt layer, frame band).
  Held-back: 0.91 sealed 3D, 0.92 SynapseNet; vesicles with real labels 0.88; **placenta with real labels fails (0.35 to 0.65, 2 volumes)**.
- **Verdict:** quality = calibrated chance the mask is fine; Accept from conformal cut-offs per sequence or volume (at most 5 / 10 / 20% bad
  among accepted on our data). Lamella: 8 to 10% bad among accepted with 30 to 40% reviewed at the 10% target. Placenta's 11 volumes are too
  few: cautious mode never accepts there. Image problems do not change the verdict (warning only).
- **Reason shown:** the kind of difference from the vote of the other masks: right 77 to 83% (loop), 64 to 100% (held-back), against 36 to
  70% for always naming the commonest kind. With one mask, no named mistake yet. **Map:** where the other masks disagree.

**The 13 questions** (details and intervals in the decision sheet):

| # | Answer |
|---|---|
| 1 Techniques per kind of evidence | Agreement wins with several masks on all datasets, also on real 3D model mistakes (vesicles 0.99, placenta 0.91 to 0.95, SynapseNet 0.97). One mask: small loose pieces and borders on real edges carry over between objects; self-learned image fit is strong on placenta against the vote (0.98) but not against the real label |
| 2 Do they cover different mistakes? | Every kind of mistake is caught by some check (0.7 or more) on lamella and placenta; on vesicles merged vesicles (0.62) and too-thick membranes (0.70) are gaps |
| 3 Which to trust, when | Only the number of masks matters (R1, R7, D3) |
| 4 When they disagree | **Not a reason to review:** masks on which the kinds of evidence disagree are less often bad than average (AUROC 0.25 to 0.36 for "spread means bad"); bad masks are flagged by all of them. When they do disagree, trust agreement with the other masks (vesicles: right 75% when it says bad and image fit says good); elsewhere neither side beats the base rate. `design/q4.py` |
| 5 Into one score | The simplest: one check or a plain average. `pillars` beat random groupings in 0 of 15 tests |
| 6 What the score means | Calibrated chance the mask is not in the worst quarter (isotonic, on our masks) |
| 7 Accept / review / reject | Conformal cut-offs per sequence: about 10% bad among accepted costs 30 to 40% reviewed (lamella), 25 to 35% (vesicles) |
| 8 Where to look | All maps together, 10% of the area: lamella 63%, vesicles 58%, placenta 23% of wrong pixels (random near borders 15 / 17 / 10%); on 3D disagreement alone is as good; darkness adds nothing |
| 9 Is the reason true? | From the vote of the other masks: mostly yes (above); from the weakest check: no (17 to 53%) |
| 10 A new dataset | One-mask recipe chosen on the other objects carries over (lamella 0.92, placenta 0.94, vesicles 0.90, SynapseNet 0.95 / 0.88 without its broken model); weaker on a structure we never designed for (MitoEM mitochondria 0.79; 0.85 to 0.88 when tuned on it) |
| 11 Do we believe it? | `workspaces/will/overnight/design/explanations.html` (11 cases explained three ways) and four visual rounds in `visual/visual-log.md` |
| 12 Judge router (R7) | **Do not ship** (below) |
| 13 Design of the judge | No pillars in the calculation; the simplest recipe by number of masks (D1 to D9 in the decision sheet) |

### R7 verdict: do not ship the judge router

The image router never beat the fixed recipe on cases it never saw: vesicles +0.0003 quality lost (0 to +0.001; a gain worth having, a fifth
less loss, is ruled out), placenta identical, lamella level with the **shuffled-features control** (so any difference is not from the image).
R1 found nothing to route (the check that wins on half of a case's masks does worse on the other half: lamella -0.0012, vesicles -0.034).
Calibration from one checked lamella frame: no gain (-0.0001, -0.0005 to +0.0001); not testable on 3D (needs checked blocks).

**Also found (M2, a lead):** one 3D mask shows whether a slice-by-slice or a full-3D method made it, on model families never seen in training
(SynapseNet 0.99, vesicles 0.81, placenta 0.72 right; chance 0.5), mostly from how much it jumps between slices. It could tell a model builder
"this looks slice-by-slice; its mistakes are of that kind". `workspaces/will/overnight/design/m2.py`. **But (M1) do not suggest a method from the
mask's main mistake:** that does worse than always suggesting the best method (vesicles -0.20 Dice, placenta -0.07, SynapseNet level), because the
method with the least of one kind of mistake is lopsided. `m1.py`.

**Repair, measured not built (Will's idea):** on 3D, a vote of all masks weighted by the judge's scores is never worse than the judge's
pick and sometimes better (Dice against the truth: placenta 0.85 against 0.81, SynapseNet 0.87 against 0.86, vesicles equal; the best single
mask, found with the truth, 0.92 / 0.87 / 0.86). A plain vote is unsafe when one model is broken (SynapseNet 0.82). Lamella was settled on
15 Dec: no repair feature. Suggest: an optional "combined mask" (score-weighted vote) for 3D, not region-by-region repair. `workspaces/will/overnight/repair.py`.

**The heavy yardstick (a small 3D CNN on the image and one mask, trained on our real model masks):** no better than the simple checks.
One mask, spot the worst quarter: vesicles 0.74 (simple 0.83 to 0.86), placenta 0.98 (0.99), SynapseNet 0.94 (0.87 plain average, 0.95 recipe).
Staying simple costs nothing we can measure. `workspaces/will/overnight/neural_yard.py`, `design/neural_compare.py`.

**Track 4, with the real judge and one mask:** image changes barely move its quality (rank correlation with the original 0.93 to 1.00 for noise,
blur, low contrast, brightness; 0.85 for blur on vesicles). A good-looking mask in the wrong place is caught: shifted by 8% of the width,
AUROC 0.94 (lamella) and 0.75 (vesicles); taken from another image, 0.91 and 0.90. `workspaces/will/overnight/track4.py`.

**A second outside dataset, a structure we never designed for (MitoEM 2.0: mitochondria in FIB-SEM, 21 volumes of 6 tissues, real labels;
our models trained on 3 tissues and run on the other 3, Dice 0.04 to 0.90):** harder. The one-mask recipe chosen on our three datasets, applied
unchanged, spots the worst quarter at 0.79 (0.80 with other masks); the plain one-mask average 0.76, barely above the image-only control
(0.75), because whole tissues fail together. Recipes tuned on MitoEM itself reach 0.85 to 0.88, and agreement is weaker when every model fails
on an unseen tissue in the same places. Reasons from the vote still beat the baseline (69% against 60%). **So: on a new structure, expect about
0.8, and tune on a few labelled volumes if you have them.** `workspaces/will/overnight/design/out/compare_mito.md`, `d8_mito.md`.

**Known failure modes** (`workspaces/will/overnight/notes/failures.md`): agreement distrusts the odd one out when most masks come from one
kind of model, even when the odd one is right (placenta WL018); blocky masks with wrong classes inside regions slip through on lamella; with
one mask, a drawing style unlike most masks is flagged although it is good (the given lamella models); extra rings on vesicles go unnoticed.

**Decisions for 09:00, each with a suggestion.**
1. **Drop the pillars from the calculation, keep them as headings?** Suggest yes (draft ledger entry in the decision sheet).
2. **Ship `overnight_judge.py` as the app's judge?** Suggest yes, with "one placenta mask: review only" and the placeholder flag off once agreed.
3. **What do we promise with one mask?** Suggest: order the queue and point at places for all objects; Accept only for lamella and vesicles.
4. **Reasons:** show the kind of difference from the vote with several masks; with one mask show the map only. Suggest yes.
5. **Open the lamella holdout once** for the final number, with the frozen judge? Still shut; the team decides.

## Frozen before the one final look (16 Dec, 02:55 UK)

_Written and pushed before the sealed volumes or the labelled 3D volumes were scored. Nothing below changes after the look._

- **Designs to check:** `by_job` (leading), `one_check`, `flat`, `pillars`; controls `image_average`, `random_score`.
- **Checks (shortlist, nine at most):** shape_frag, fit_edge, shape_layer (lamella), fit_self, cond_dark, shape_frame (3D), agree_vote,
  agree_median, agree_ds. The frozen judge `workspaces/will/overnight/judge/params.json` (version overnight-2) uses only these plus
  fit_tex, agree_fitw, shape_zjump and agree_size in some 3D situations, as chosen on the loop folds.
- **Parts:** vesicles 14 sealed volumes and placenta 5 sealed volumes (truth = vote), vesicles 5 and placenta 2 labelled volumes (truth = the
  real label, read here for the first time by the overnight run). The lamella holdout stays shut.
- **Loop numbers to compare with (rung 3, 02:45):** spot with one mask `by_job` 0.91 (0.88 to 0.95), `flat` 0.90, `pillars` 0.89; spot with
  several masks `by_job` 0.955 (0.94 to 0.97), `pillars` 0.93; pick `one_check` level with the best; reasons from the vote right in 77 to 83%.

## Priority order: useful answers early, then keep going (read this first)

_Will, 15 Dec 22:25._ The plan below is bigger than one night. So the night runs in rungs: **each rung ends with answers pushed to
`main`**, so that if the run dies at 03:00 we still have something to decide on at 09:00. Never wait for a later rung to report an
earlier one. After the last rung, **keep running** down the reserve list until 08:30: a finished list is not a reason to stop.

**The morning brief.** From the end of rung 1, keep a section called `## Morning brief` at the very top of this file, above this one,
and rewrite it (do not append) at the end of every rung and at least every 90 minutes: what is answered so far, with numbers and
intervals, what is running, and what failed. Fill the answers table in `2026-12-15-judge-design-decision.md` as each answer arrives,
marked `first pass` until final. Push both straight away. The 08:30 report replaces the brief.

| Rung | Clock (latest) | Work | Answers it gives at 09:00 |
|---|---|---|---|
| 0 | start + 30 min | Safety check. **Start 3D track 1 training on the GPU at once** (it has the longest lead time; begin with 2D slice-by-slice and full 3D on vesicles, one seed pair), then the quick lamella fold models beside it | Nothing yet, but the GPU is never idle from here |
| 1 | 01:00 | Frozen scorer (checks in step 1 of the loop). Design tables in `workspaces/will/overnight/design/` built from **what already exists**: lamella dev with the 3 given models, the 3D candidates, and the technique values already computed in `workspaces/will/sweep-*`, `per-class/`, `conditions/` and `workspaces/fred/standalone/`. No new techniques. Score `one_check`, `flat`, `by_need`, `pillars` and the controls (`random_groups`, `random_score`, `image_average`), jobs pick and spot, with 0 and several other masks | **D1, D2, D6** first pass, on lamella; questions 1 and 5 for existing techniques |
| 2 | 03:00 | Verdict curve: wrong accepts against share sent to review, and the conformal cut-off counted per milling sequence (question 7). First **R1** and first **R7** on lamella with the new fold models. **Does agreement still win on the first track 1 3D masks?** (question 1 for 3D, the biggest unknown). D7: how often the top reason names the real main mistake | **Q7, R7 first pass, D7**, and the first 3D result on real model mistakes |
| 3 | 05:30 | All ten designs scored (A1). Track 3, mistakes × technique on track 1 masks. Track 6 review gain at 5, 10, 20% with disagreement, darkness and both. R5 and R6. `check_design_data.py` passes (without `--final`) | **A1 / question 13, D3, D4, D9**, questions 2 and 8 |
| 4 | 07:30 | Try to break the leading design (worst dataset, one mask, bad images, new seeds). One look at the held-back part. Labelled 3D volumes once with the frozen shortlist. Minimal `explanations.html` (12 cases) | Final numbers for the brief |
| 5 | 08:30 | Report at the top of this file, decision sheet filled, `check_design_data.py --final` passes, pushed | Everything |

**If the chat stops (usage limit, crash):** a timer on the workstation (`workspaces/will/tools/overnight-keepalive`, installed 22:48) checks
every 10 minutes. If the chat's transcript has not changed for 40 minutes, it starts a headless Claude in the overnight worktree that
carries on from `workspaces/will/overnight/STATE.md`, retrying until the limit resets, and it stops itself at 08:30 or on the `STOP` file. So:
**keep `STATE.md` good enough to take over from at all times**, and never let a job run 40 minutes without writing anything to the chat (`launch --wait`
returns within 25). Log: `data/_work/overnight/keepalive.log`.

**Rules that keep the rungs on time:**

- **Time-box every item at about twice its expected time.** If it overruns, park it: one line in `results.tsv` saying where it got to,
  and move on. Come back to it only from the reserve list.
- **Highest return first.** Reuse computed values before computing new ones; lamella and existing 3D candidates before outside data;
  first-pass answers to the 09:00 decisions (D1, D2, D6, D7, Q7, R7, A1) before anything else. If a rung is late, cut from the bottom of it,
  never skip the push at its end.
- **Run in parallel, not in turn.** GPU training (track 1) runs in the background all night under `launch`; the CPU does the analysis
  of the rungs meanwhile. Use `launch --wait` in the background while you work, never as a pause.
- **Fred's visual loop** (one material per round, `visual-log.md`) runs in the gaps while jobs train, at most about 30 minutes a round,
  starting from rung 2. It feeds new checks into rung 3 onwards.
- **Later and only if the rungs are on time:** outside datasets (track 1 step 3) and ready-made models beyond one quick try, R3, R4,
  M1, M2, the neural yardstick, the full gallery (track 8). These are the start of the reserve list, ahead of the list at the end of
  the timetable.
- **Never stop before 08:30.** When everything above is done, go down the reserve list: new seeds and splits on the main results, more
  model kinds, outside data, failure search, untested ideas. Each job must still answer one of the 13 questions.

## The pillars are an open question (read first)

_Added 2026-12-15, 22:15 UK, Yoel with Claude._ **The main thing the night must deliver is the data for one design decision: how the judge should work, and whether it has
pillars at all.** The decisions, the designs to compare, the tables to save and the sheet to fill in are in `2026-12-15-judge-design-decision.md`. Read it
before building the scorer, because the scorer has to write those tables from the start. Wherever this plan says "pillar", read "kind of evidence".

## Corrections from the audit (read first)

_Added 2026-12-15, 22:00 UK, Will with Claude. Source: `2026-12-15-findings-audit.md`. These override anything below that
says otherwise._

- **The lamella holdout stays shut all night.** Do not open it, not even "once, at the end". Only the team can agree to
  open it (`docs/decisions.md`). It is also no longer blind for image fit: the all-169 texture run implies about 86% on it.
- **Track 1 is circular for the disagreement pillar.** New masks are scored against the vote of the given candidates.
  So any agreement or disagreement technique run on track 1 must compare a new mask only with other new model masks,
  never with the given candidates or their vote. Otherwise it is scored against its own target.
- **Look at the held-back part once,** at the end, for the final version only. Do not choose, keep or revert on it
  during the night: that makes it a validation set. Choose on folds inside the loop's own part.
- **Known results to reproduce in step 1:** lamella only (agreement among the three models, AUROC 0.93). Take the
  vesicle 0.89 from `workspaces/will/sweep-vesicles/results/gt_rows.csv` instead of rescoring the labelled volumes.
- **The 3D candidates are a fixed damage design** (vesicles: 4 types × 2 nested levels; placenta: mostly strict subsets
  of the truth). Agreement wins on them by construction. Treat a 3D result as real only if it holds on track 1.
- **Lamella comparisons:** fix the shared random generator in `workspaces/will/sweep-lamella/signals.py` (`_gauss_fit`)
  or average over seeds. Report top-1 counting each milling sequence once, with a cluster-bootstrap interval. Gaps under
  about 5 points are noise.

## Image conditions and retrain advice (read second)

_Added 2026-12-15, 23:00 UK, Will with Claude. Source: `2026-12-15-error-conditions.md` (code in
`workspaces/will/conditions/`). These add to the tracks below._

- **Do not redo:** the condition-aware vote on lamella (trust each model by brightness, contrast or border distance,
  learned on 4 folds). It cuts wrong pixels by about 7.5% overall and gives nothing on disputed pixels. That settles the
  09:00 repair question for lamella: no repair feature.
- **Track 3, kinds of mistake:** add image-condition kinds (shadow, bright glow, curtaining or texture, flat, border, frame)
  next to the shape kinds. Use `workspaces/will/conditions/model_report.py` (`profile_case`, then `report`). Run it on the
  track 1 masks in both modes: label-free (the other new masks) and against the vote. Question: does label-free retrain advice
  hold on real 3D model output, as it does on lamella (finds 2 of 3 top weaknesses in its top 3, all 3 in its top 6)?
  Apply the track 1 rule: compare new masks only with other new masks.
- **Track 6, error maps:** add a darkness map as a second channel next to disagreement. On lamella it catches 36% of the
  pixels all three models get wrong (luck 20%), which disagreement cannot see. Measure review gain at 5, 10 and 20% of the
  area for disagreement alone against disagreement or darkness.
- **Track 5, outputs:** the layer should also give the model builder one block per mask source: its top weaknesses by
  material and condition, with advice and the cases to correct first (`report(...)["text"]`). Label-free by default;
  from the expert's corrections once the queue has returned some.

## Fred's additions: look at the images every round (read third)

_Added 2026-12-15, 22:20 UK, Fred with Claude. Full text: `workspaces/fred/overnight-plan-amendments.md`. These add to the tracks below and
replace nothing._

- **Visual loop, all night, beside the 3D work:** each round, open the worst images for one material, say what is physically wrong, and
  only then choose the next experiment. Test each idea on images the loop did not look at.
- **Where to look first on lamella:** lamella against background (38% of deep wrong pixels, 29 sequences), then Pt borders (27%, 14
  sequences). Cracks are 1%, so leave them. The five worst sequences are c18, c02, c31, c17 and c24.
- **Track 6:** darkness maps on vesicles and placenta too, and darkness together with edges.

By 09:00 we want everything we need to set up the **judgement layer**: the box in the design where the pillars turn an image
and its masks into a score, a reason and a verdict. It is the part that matters most, so every experiment must help settle
one of the questions in "What the judgement layer has to decide".

## For the Claude running this

**To start (Will):** open Claude in a fresh worktree on the workstation, in a permission mode that will not stop to ask,
and say: *"Read `docs/notes/2026-12-15-overnight-plan.md` and run it until 08:30. Work on your own; nobody is awake."*
Stay until the safety check below has passed. To stop it: `touch data/_work/overnight/STOP`.

You run this night by yourself: plan the order, write the code, run experiments, judge the results and choose the next
experiment from what you learned. The tracks below are the starting point, not a fixed list. Add, drop or reorder as
results come in, and do not stop because the list is done or something failed. Never wait for an answer; choose and write
down why.

**Aim:** the best possible scoring of masks and images the rules have **never seen**, with few, fast rules that a
microscopist can follow.

**Work in a closed loop:**

1. Build one scorer first. Check that random scores give chance, true quality gives a perfect score, and it reproduces
   known results (agreement among the three lamella models, AUROC 0.93; vesicle median overlap, Spearman 0.89). Have a
   subagent look for leaks. Then freeze it. Never change it to make a result look better.
2. Build the **simplest complete judgement layer** from techniques we already have: image and masks in; score, reason, error
   map and verdict out. Score it. That is the baseline, and it must exist before any new technique is built. From then on,
   judge every change by what it does to the whole layer, not only to one pillar.
3. Change one thing, score it, and **keep it only if** it improves on unseen data by more than the noise, or does as well
   with fewer rules or in less time. Otherwise undo it. Regularly try *removing* rules.
4. Put the effort where the table of pillar, dataset and one or several masks is weakest. Follow up on what works: other
   datasets, worse images, what it misses. Look at real failures before fixing a technique, and drop it after two tries.
5. Hold back part of every dataset that the loop never sees, and check the best version on it a few times in the night. If
   the gain disappears there, go back to the simpler version.

**Do not break the machine.** It ran out of memory twice on 15 Dec (`2026-12-15-workstation-memory-safety.md`).

- Start anything heavy (GPU, over 4 GB of memory, or over 2 minutes) with `shared/overnight/launch`. It caps memory and
  time, and refuses a job that would leave the machine short. If it refuses, make the job smaller. Do not work around it.
- **Safety check, before anything else:** `launch --status` looks right, `launch -n too-big -m 500 -t 1 -- true` is refused,
  and a job capped at 2 GB that tries to use 4 GB is killed while your session survives. If not, run nothing heavy.
- Measure one worker's memory before starting many. Cache per case, so a killed job resumes.
- While you only have jobs to wait for, run `launch --wait` as a background command. It returns when a job ends, or after
  25 minutes, so your session never sits idle for good.
- Check free disk before downloads, and delete only files you made tonight.

**Lines not to cross:** no lamella holdout, no Zenodo 21804785, no paid APIs, no Slack or email, no `sudo`, no force push,
and do not stop processes you did not start. Score the labelled 3D volumes once, at the end, with the final shortlist.

**Save every raw value, not only the averages.** Keep one table with a row per mask: dataset, case, where the mask came
from, its true quality, which mistakes it has, and the value and run time of every technique. Anyone can then answer a new
question in the morning in minutes, without rerunning anything. Put it in `data/_work/overnight/`, with a summary small
enough for git.

**Keep a trail** in `workspaces/will/overnight/`: `results.tsv`, one row per experiment including failures (what, why,
score, time taken, kept or not), and `STATE.md`, with what is done, running and next, good enough for a new session to take
over. Push at least every 30 minutes.

**By 08:30,** put a one-page report at the top of this file and push it: what failed first, then the recommended
judge (its design, with or without pillars, which techniques are in it, when it accepts, reviews or rejects), then an answer to each of
the 13 questions with its numbers: baseline against final on the held-back data, what carries over and what does not.
Give the **router verdict (R7)** a heading: ship, do not ship, or could not tell, with the numbers. Fill in the answers in
`2026-12-15-judge-design-decision.md` and link it at the top of the report. The design data is complete only when `shared/overnight/check_design_data.py` says so.
End with the decisions we need to make, each with a suggestion.

## Why the plan grew

**Our 3D masks are probably not real model output.** They look like the true answer with deliberate damage: 30 of the 40
labelled vesicle masks only remove parts or only add parts, exactly. Their mistakes cancel in a vote, which real models'
mistakes do not (`2026-12-15-3d-agreement-as-stand-in.md`). So agreement's 0.89 to 0.99 on 3D may not carry over to real
users, and we have no 3D test that would tell us. Track 1 builds one. The same fact helps us: because the mistakes cancel, the
vote of the given masks is almost the true answer, so we can test new 3D masks on nearly all of our volumes, not only 7.

## What the judgement layer has to decide

By 09:00 each row has an answer with numbers, or a clear "we could not settle this, because".

| # | Question | Evidence we need | Track |
|---|---|---|---|
| 1 | Which techniques go in each pillar? | Every technique on every dataset, on masks with **real model mistakes** | 1, 2 |
| 2 | Do the pillars cover different mistakes? | Which kinds of mistake each technique catches, and which nothing catches | 3 |
| 3 | Which pillar do we trust, and when? | Results split by situation: one, two or many masks; clean or poor image; shared or scattered mistakes | 4, 5, 5b |
| 4 | What if the pillars disagree? | Every case where they do: which one was right, how often, and what gives it away | 5 |
| 5 | How do three pillars become one score? | Complete layers compared side by side on data they were not tuned on | 5 |
| 6 | What does the score mean? | Predicted against true quality, and how sure it is | 5 |
| 7 | When do we accept, review or reject? | Wrong accepts against the share of cases sent to a person, at every cut-off | 5 |
| 8 | Where should the expert look first? | How much the mask improves for each flag checked, under different orderings | 6 |
| 9 | Is the reason we give the true one? | When we say "membrane too thick", is it? Checked against the real mistake | 3, 6 |
| 10 | What does a new dataset need? | The layer run on a dataset it knows nothing about, with and without physical ranges for the object | 4, 7 |
| 11 | Do we believe it ourselves? | Pictures of hits, misses and false alarms, one page per technique | 8 |
| 12 | Is the judge router worth shipping? | Test R7: the complete judge with and without it, on cases it never saw | 5b |
| 13 | **What is the right design for the judge? Pillars or something else?** | Test A1: the same techniques in ten designs. Sheet: `2026-12-15-judge-design-decision.md` | 5b |

**If the night runs short: 1, 3, 5 and 7,** plus pictures of the failures, and a first version of R7 and A1 (questions 12 and 13). Those two
reuse the same table, and the team wants both answers at 09:00. A smaller set of techniques tested on real mistakes beats a large one tested
only on damaged copies.

## Scoring rules

- **Two jobs, reported separately:** ranking the masks of one case, and spotting a bad mask across cases. On lamella,
  finding the human-corrected mask is a third.
- **The human-corrected lamella mask is not a candidate,** except when the test is finding it. It is the truth, so it
  inflates agreement and makes a disagreement map unable to miss an error.
- **Count each milling sequence or volume once,** not only each image. **Lamella, vesicles and placenta weigh the same** in any
  overall number, so an easy gain on lamella cannot hide a weak 3D score.
- **Error maps** are compared with random pixels near mask borders, not only with random pixels anywhere, and report their
  blind share: mistakes that all candidates make in the same place.
- **Search widely only where there is plenty of data:** lamella dev (nested folds), outside data, and new model
  masks on the unlabelled 3D volumes, scored against the vote (track 1). The 5 and 2 labelled volumes are checked once, with a shortlist of at
  most nine techniques in all, whatever pillar they belong to. The lamella holdout stays shut until the team agrees to open it.
- **Simple first:** a technique or formula stays only if it beats the simpler one by more than the noise
  ("Simple first" in `2026-12-15-deliverable-hld-proposal.md`).

### Guarding against overfitting (Will, 15 Dec, suggested)

How much data we really have: lamella dev is 132 images but only 42 milling sequences (the best technique drops from
59% to 50% when each sequence counts once); 3D has 5 and 2 labelled volumes (one standard error on a rank correlation
is about 0.1). The trained 32-technique lamella mix already overfits: 64% overall, 8 to 15% on one fold. On top of the
rules above:

- **Headline numbers are per sequence or per volume,** with an error bar from resampling sequences, not images.
- **Every choice is made inside the folds:** which technique, which setting, which chain, which combiner. The score we
  report is the one on the fold that was left out of the choosing, never the best of many on the same data.
- **Count the tries.** Report how many techniques or settings were compared before the winner, so a reader can judge
  how lucky the winner may be.
- **Fixed rules over trained weights,** unless the trained one wins on every fold.
- **Select on real-model masks** (track 1) and outside data, not on our 3D candidates. Their mistakes cancel in a vote
  (`2026-12-15-3d-agreement-as-stand-in.md`), so tuning on them tunes to how they were made, not to real models.
- **Freeze the 3D shortlist in this note before** the labelled volumes are scored, and keep the lamella holdout shut
  (corrected 15 Dec 22:00, see "Corrections from the audit").
- **Show uncertainty in the tool:** e.g. "0.89 (5 volumes, ±0.1)".

## One interface

Proposed, so that tonight's code becomes the product. Will to confirm before anyone builds on it.

```python
def technique(image, mask, others=None, spacing=None, ranges=None):
    # image, mask: 2D or 3D arrays. others: list of other masks, or None. spacing: pixel size per axis, or None.
    # ranges: normal values for this kind of object, for physics techniques, or None.
    return {"value": float,      # the measurement, in its own unit
            "map": array_or_None,  # how suspicious each pixel is, higher = worse
            "reason": str}       # one sentence an expert can check in the image
```

It never sees a filename, slot letter, dataset name or the answer.

The complete judgement layer returns what `judge(...)` returns in `2026-12-15-product-system-design.md` (also proposed), so
the winner can replace the fake judge in the product without rewriting.

## Tracks

### Track 1. Masks with real model mistakes (GPU, start first, mostly 3D)

1. **Our own 3D volumes, first and biggest.** No download needed. A vote of the given masks matches the true answer at 0.98 to
   0.99 Dice on all 7 labelled volumes (vesicles: 4 or more of 8; placenta: 3 or more of 10), so it can stand in for the
   truth on the unlabelled ones (`2026-12-15-3d-agreement-as-stand-in.md`, with its limits).
   - Train on the votes of some unlabelled volumes and predict the others, so every volume gets masks from models that never
     saw it: 42 tomograms and about 16 placenta volumes. Leave out WL006 and WL007, where the vote fails.
   - Make about 8 models per dataset with different mistakes: 2D slice by slice in one direction, 2D in three directions
     merged, and full 3D; with few or many volumes; short or long training. The organisers' own tool works on 2D slices.
   - Include pairs that differ in **one** thing, such as 2D against 3D with the same training volumes, and repeat at least one pair
     with a second random seed. Track 5b needs this to tell a method's mistakes from one model's luck.
   - Score only these new masks against the vote, never the given candidates.
   - Keep a third of the volumes out of the loop as the held-back part.
   - Never train on the 7 labelled volumes. Predict them too, and keep those masks for the one final check against the real
     answer. It also shows whether the vote misled us.
   - **Then add ready-made models (Will's idea),** such as MemBrain-seg for vesicle membranes and micro-sam or SAM2. They were not
     trained by us, so they make mistakes of a different kind. Use them as they are, check the licence, and drop any that needs
     more than an hour to get running. A model that marks every membrane is useful too: it is a real way to be wrong.
2. **Lamella:** about 8 models of different quality, trained on four dev folds, predicting the fifth. 2D models are quick, so
   this must not hold up the 3D training.
3. **Outside 3D data, to test whether it carries over:** _(Will, 15 Dec 21:10: SynapseNet, MitoEM 2.0 and the SAM2, micro-sam and MemBrain-seg weights are
   downloading to `data/outside/`; see `README.md`. Check the `.log` files there before downloading anything again.)_ after the first two, smallest download first. Train on some volumes
   and predict others, the same way. Organisers welcome extra datasets (event note).

   | Data | Stands in for | Checked 15 Dec |
   |---|---|---|
   | [CryoVesNet training set, EMPIAR-12195](https://www.ebi.ac.uk/empiar/EMPIAR-12195/) | vesicles, cryo tomograms of rat synaptosomes | 8.9 GB with the raw tilt series |
   | [SynapseNet training data](https://zenodo.org/records/14330011) | vesicles, other microscopes | 5.5 GB, CC BY 4.0 |
   | [HiP-CT kidney vessels](https://pmc.ncbi.nlm.nih.gov/articles/PMC11549215/) | placenta: a branching tree in synchrotron CT | data download and licence not checked |
   | [MitoEM 2.0](https://zenodo.org/records/17635006) | a structure we did not design for | 17.5 GB, CC BY 4.0, eight parts of 0.3 to 10 GB |

4. **Damaged copies, made to look like real mistakes.** Once steps 1 to 3 show what models really get wrong (how often, how
   big, where, shared or not), damage true masks the same way. Use them for what real mistakes cannot give us: plenty of
   very bad masks, one kind of mistake at a time, and small steps from good to bad. They answer "does the score fall when
   the mask gets worse?" and fill gaps in track 3.
   - **They do not pick winners.** The first damage we made did not look like real mistakes, and on vesicles it rated the
     CNN 0.95 and image fit 0.86, against 0.34 and 0.30 on the labelled volumes. Trust a damaged set only if it ranks
     techniques in about the same order as real model masks do, and report that check.
   - More copies of the same 7 volumes are not more evidence about new volumes.

- **First result to report:** how many mistakes the models share, and whether agreement still wins. If it does not, the
  3D plan for several masks changes.
- **Never** use Zenodo 21804785 or the model weights in it. Before using outside data, check that none of its images are
  ours. If one is, drop it. Do not look up answers for our own cases.

### Track 2. Technique library and wide screen (CPU)

Wrap the techniques we already have in the interface, merge near-duplicates, and run them all on everything. Then add:

| Pillar | New techniques |
|---|---|
| **Image fit** | Membrane profile: do the mask's edges sit on the dark band's edges? (W2). Texture inside against outside (the best placenta lead so far). Self-fit of the border, simple features first (W1). Border sits on a real edge, at several widths. Rebuild the picture from the mask and compare. **Reverse classification accuracy** ([Valindria et al. 2017](https://arxiv.org/abs/1702.03407)), lamella only: train the simple per-image class model on the candidate as if it were true, apply it to the most similar dev images *in other folds*, and score against their proofread labels. One mask, absolute score, the standard published method, so worth having even if it loses |
| **Physics** | Per-object size, thickness and roundness against an expected range (W5). Vesicles the mask leaves out (W12). Rougher between slices than within them (W11). Slab rules for lamella (W4). Loose pieces, holes, broken branches |
| **Disagreement** | Median overlap. Vote at one third of the others (W7). Both with near-copies merged. Disagreement weighted by image fit (W8). Spread between masks as a sign of a hard case (W14). **Dawid–Skene** ([1979](https://doi.org/10.2307/2346806)): estimate each candidate's per-class reliability from the agreement table alone, and weight its vote by that instead of counting all equally. Gives a readable reason ("model C over-calls cracks") |

Try several settings of each on the wide-search data and keep the setting that is stable, not the one with the top score.

### 3D needs its own answers (CPU, alongside tracks 2 to 6)

Two of our three datasets are 3D, all three count equally, and 3D is where we know least. No technique judges a single 3D
mask well yet (best on the labelled volumes: membrane thickness, 0.43). So **3D gets at least two thirds of the GPU time and
at least half of the experiments.** Besides the techniques in track 2, settle these:

- **From parts to one score.** A volume can be fine on average and broken in one corner. Compare the average over blocks or
  objects, the worst tenth, and the number of bad objects.
- **Slices.** In the vesicle data, slices look about twice as far apart as pixels. Test whether measuring in real distances
  changes the result, and whether breaks between slices mark the places where slice-by-slice models go wrong.
- **Objects, not only voxels.** Vesicles missed, invented, merged or split. Placenta branches broken or falsely joined. A
  small error in voxels can be a large one in objects, so report both.
- **Flags a person can use.** Group the error map into regions, and measure how much the mask improves per flag and how many
  slices the person has to open.
- **Speed.** Can the score come from a sample of blocks instead of the full volume, and how much is lost?

### Track 3. Which mistakes does each technique catch? (CPU)

Sort real mistakes into kinds: missing object, extra object, border too thick, border too thin, two objects merged, one
object split, wrong class. Fill in technique × kind. Two techniques that catch the same kinds are one technique, so keep
the simpler. A kind that nothing catches is a gap to name in the write-up.

**Also segmentation method × kind of mistake (Will's idea):** experiments M1 and M2 in track 5b. Record each model's recipe on every row.

### Track 4. Does it generalise? (CPU, after the first masks from track 1)

| Test | Passes if |
|---|---|
| Leave one model out | it still works on masks from a model it was not tuned on |
| Leave one milling sequence or volume out | same, for images |
| **Leave one dataset out** | settings from the others work on the one left out |
| Change the image: noise, blur, contrast, brightness, resolution, 8 and 16 bit | the score barely moves for the same mask |
| 1, 2, 3 and more masks | it degrades slowly, and one-mask techniques take over below three |
| Most masks are wrong, or share a mistake | we know when agreement misleads |
| A good-looking mask in the wrong place: shifted, or taken from another image | image fit catches what physics cannot |

A technique that wins on one dataset and fails here is marked as belonging to that dataset only.

### Track 5. The judgement layer itself (CPU, from the start, all night)

Build complete layers and compare them on the same cases. Start with the first two, and add the rest as techniques arrive. In the decision sheet, A is
`one_check`, B and C are `pillars`, D is `situation` and F is close to `learned`. E is a way to build a technique, so it fits in any design.

| Layer | How it decides |
|---|---|
| A. Best single technique | The bar to beat |
| B. Plain average | Every pillar counts the same |
| C. Weakest pillar decides | One bad pillar is enough to send the case to review |
| D. Trust switch | Picks which pillar leads from the number of masks, whether they share mistakes, and image quality |
| E. Designed chains | One technique feeds another, for a reason |
| F. Small trained formula | Only if it wins on every fold |

- **Layer D is the leading candidate (Will, 15 Dec):** the sweeps split on how many masks there are and whether they share mistakes, not on pillar. Report "does D beat the best fixed pillar in each situation?" first, and test D with reverse classification accuracy and Dawid–Skene (track 2) in place of their pillar's current best.
- **Judge router (Yoel's idea), a version of layer D:** experiments R1 to R6 in track 5b.
- **Compare them in every situation in question 3,** with the settings made without the dataset being scored. Choose the
  layer that holds up best in its worst situation, not the one with the highest average.
- **One scale:** try rank within the case, distance from a known physical range, and distance from what is normal across
  unlabelled images. Only the last two work with one mask.
- **When pillars disagree,** list the cases and find out who was right. Test whether disagreement between pillars is itself
  a good reason to choose Review.
- **Verdict:** a wrong Accept is the costly mistake, because nobody looks at it again. Draw wrong accepts against the share
  sent to review, and suggest cut-offs for the product's three modes, cautious, balanced and lenient. Use WL006, WL007 and WL016 as real
  examples of bad placenta masks.
- **Chaining (Will's idea, not agreed):** let one technique feed another where there is a reason, such as agreement between
  masks showing image fit what each class looks like. Design a few chains and test them against their best single member.
  Do not search free-form mixes: they overfit on our few labelled cases. Each pillar still reports its own score.
  The proposal with its evidence and chains to test: `2026-12-15-pillars-and-chains.md`.
- **Drop one pillar at a time,** with one mask and with several. Fred has the smallest set for finding the corrected mask
  (`workspaces/fred/smallest-set/`). Spotting bad masks continues in `workspaces/yoel/pillar-combos/`.
- **A promise on Accept (Will's idea, conformal risk control):** choose the cut-off so that "of accepted cases, at most X% are bad,
  with 90% confidence". Say first what counts as bad. Count sequences or volumes, not images or masks. Lamella dev has about 42
  independent cases, so 5% cannot be shown; aim for 10% and report the X that the data supports. Try it on the vesicle volumes too.
- **Is the number honest?** When we say 0.9, is it 0.9? Check on cases left out, and show how sure the layer is.

### Track 5b. Routing: does the best technique, or the best method, depend on the image? (CPU, after the first track 1 masks)

_Added 2026-12-15, 22:10 UK, Yoel with Claude. Background and the lamella test already done: `2026-12-15-judge-router.md`. Helps settle
questions 3, 12 and 13. It trains no extra models beyond track 1's. If time is short, R7 and A1 still run, in a first version; the rest give way._

**What the data allows (checked 15 Dec):** the 3D files carry no voxel size and no session, so neither can be a feature. Vesicle
tomograms look much alike (noise 0.030 to 0.051 after stretching each middle slice to the same range), so a router has little to work
with there. Placenta varies far more (0.001 to 0.016), but its two noisiest volumes, WL006 and WL007, are left out because the vote
fails on them. That is why R3 makes its own bad images.

**Setup for all of them:**

- **Table:** one row per case × technique, plus the image features: noise, contrast, sharpness, stripes, overall brightness, and the share
  of dark pixels inside the masks (never the truth). Fix the techniques (at most 8, from different families) and the features before looking at any result.
- **Score of a technique on a case:** true quality of the mask it picks, minus that of the best mask there. Also its rank correlation
  with true quality. Truth is proofread for lamella dev and the vote for new 3D masks. Agreement uses only other new masks.
- **The bar is the best fixed technique, chosen on the training folds,** separately for each dataset. Otherwise a router that only
  recognises the dataset looks clever. Folds split by milling sequence or volume.
- **Control:** the same router with the features shuffled between cases. It must do clearly worse.

| # | Question | Experiment | Useful if |
|---|---|---|---|
| **R1** | Is there anything to route? **Run first** | Split each case's masks into two halves by model. Does the technique that wins on one half also win on the other, more often than the best fixed technique does? Lamella now has about 11 model masks per image instead of 3, so this is a new test there too | Clear of zero. **If not, skip R2 and R4 on that dataset:** the winner is luck, so nothing can predict it |
| **R2** | Can the image pick the technique? | Three routers only: one readable rule, nearest cases, small forest. On 3D, and on lamella with the new masks | Beats the bar on unseen volumes |
| **R3** | Which image problem breaks which technique? | Same masks, image made worse in 4 steps, one problem at a time: noise, blur, low contrast, shadow, stripes. Plot each technique's score at each step. Share the images with track 4 | Two techniques swap places at some step, **and** the rule "past this point, use the other" also helps on real images with that problem |
| **R4** | Does the best technique change *within* an image? | Cut disputed areas into patches and label them by brightness, contrast and closeness to a border. Which technique finds the true mistakes in each kind? Will's test chose between models this way, not between techniques | One rule beats the bar on unseen volumes |
| **R5** | Does one checked case calibrate the rest? | Lamella: 1, 2 or 3 checked frames, used on the rest of the sequence. 3D: 1, 2 or 3 checked blocks, used on blocks of the same volume that do not touch them. Compare with checked cases from *another* sequence or volume. Try switching technique, and a gentler re-weighting | Beats the bar, and beats the checked cases from elsewhere |
| **R6** | Should a bad image mean Review? | Keep the best fixed technique. Send cases to review by its score alone, then by its score plus image problems. Compare wrong accepts at the same share reviewed | Fewer wrong accepts at 10, 20 and 30% reviewed |
| **M1** | Can we recommend a better method? | On training volumes, learn which method avoids each kind of mistake. On unseen volumes, find the mask's main mistake **without the truth**, swap to the suggested method and measure the real gain | Beats always suggesting the method that is best overall |
| **M2** | Can a mask show what kind of method made it? | Predict 2D by slice or 3D from the mask alone (roughness between slices, loose pieces, border smoothness). Test on model families left out, including the ready-made ones | Right on families it never saw. With so few models it is a lead, not proof. Do not use it to name the given candidates' methods |

**R7. The go / no-go test: is the judge router worth shipping?** R1 to R6 test parts. This one compares complete judges, on the same cases,
none of which were used to build them:

| Judge | What it does |
|---|---|
| Fixed | The best fixed layer from track 5. **The one to beat** |
| Trust switch | Chooses by number of masks and whether they share mistakes |
| Image router | The trust switch, plus what the image looks like. Include it even if R1 says no, so the answer is on record |
| Calibrated router | The trust switch, plus one case checked by an expert |
| Shuffled router (control) | The image router with features swapped between cases |
| Perfect pick (ceiling) | The best technique for each case, using the truth. For scale only: part of its lead is luck |

- **Main measure, fixed now:** quality lost, meaning the true quality of the best mask minus that of the mask the judge picks. **Worth having** means at
  least a fifth less lost than Fixed.
- **Also report:** bad masks accepted when 20% of cases go to review, cases helped and harmed, the worst dataset, and added run time. Do it with
  several masks and with one. With one mask there is nothing to pick, so use only the bad masks accepted.
- **Keep it fair:** a checked case costs expert time. Leave it out of every judge's score, and give the others one extra case to review.
- **Verdict. Ship:** the gain is clear of zero, worth having, beats the shuffled control, and no dataset gets worse. Confirm it in the one look at the held-back
  part. **Do not ship:** the interval rules out a gain worth having. **Could not tell:** anything else. Say how many more cases would settle it.
- **Make a first version straight after R1** with the pieces that exist, and refresh it as better ones arrive.

**A1. Which design for the judge, with or without pillars?** The ten designs, the controls, the choosing rule, the tables to save and the answer sheet to fill in:
`2026-12-15-judge-design-decision.md`. Also repeat `workspaces/yoel/pillar-combos/pillar_similarity.py` on the 3D masks: are techniques in one
pillar more alike than techniques from different pillars?

- **Order:** R1, first R7 and A1, R5, R6, R3, M1, then R2, R4, M2, and the final R7 and A1. R5 and R6 come early because they fit the product as it is designed now.
- **Stop rules:** two tries per experiment. An interval that includes zero is a no; write it down and move on.
- **Report:** one line per experiment with the gain, its interval, the number of volumes or sequences, and how many versions were tried.
  Then one answer: ship a fixed layer, the trust switch, calibration from checked cases, or an image router. If nothing beats
  fixed, say so: the product is simpler.
- **Starting code:** `workspaces/yoel/judge-router/router.py` (R2, shuffled control, intervals) and `one_checked_frame.py` (R5). Both
  are written for lamella, so copy what you need into the overnight folder.

### Track 6. Error maps and the review queue (CPU)

Combine the maps, flag regions, replace the flagged regions with the true answer, and measure how much the mask improves
at 5, 10 and 20% of the area reviewed. Compare with reviewing at random near borders. Include breaks between slices,
which the team asked for on the call.

**One measurement for the 09:00 decision on repair (Will's idea):** in each flagged region, take the version our score likes
best, and compare the result with the best single mask and with a plain vote. Leave the human-corrected lamella mask out. So far
our judge loses to the vote. Measure it, do not build a repair feature.

### Track 7. The physics sheet (reading, no compute)

For lamella, vesicles and placenta: each fact, its normal range, where the number comes from, and whether our labelled
data obeys it. A physics rule is four things: a property to measure, its normal range for that kind of object, how far
outside is serious, and where in the image it broke. Rules belong to the object (lamella, vesicle, villous tree), not to
2D or 3D. Check every rule against the true masks first. "One connected piece" sounded right and the true WL011
mask has 525 pieces. Nobody has to approve it before the run.

### Track 8. Gallery and one page per technique (CPU, last)

For each technique on the shortlist: what it does in one sentence, scores with one mask and with several, the mistakes it
catches, where it fails, three hits, three misses, three false alarms, and a suggestion to keep or drop it.

### Extra: one heavy yardstick (GPU, only if idle)

One neural quality judge trained on the track 1 masks. Not to ship. It shows how much we lose by staying simple.

## Timetable: use the whole night, 10 hours or more

Hours count from the start. The report is due at 08:30 whatever the start time. If there are fewer than 10 hours, shorten
hours 3 to 8, never the first hour or the last.

| Hours | Work | Must exist at the end |
|---|---|---|
| 0 to 1 | Safety check. Build and freeze the scorer. 3D training on our own volumes starts on the GPU, with the quick lamella models beside it | The simplest complete judgement layer, scored. The scorer writes the design tables |
| 1 to 3 | All existing techniques on all data. More 3D models. Downloads of outside data (track 1) | First **3D** and lamella masks with real model mistakes, and whether agreement still wins on them |
| 3 to 6 | New techniques with one 3D mask first, the 3D questions, kinds of mistake, more layers (tracks 2, 3, 5) | All six layers compared at least once |
| 6 to 8 | Unseen models and datasets, worse images, pillars that disagree, routing, cut-offs, reviewer simulation (tracks 4, 5, 5b, 6) | A first answer to all 13 questions, and D1 to D9 on the decision sheet |
| 8 to 10 | Attack the best layer: look for cases that fool it, remove parts, repeat with other random seeds | A final layer that survived the held-back data |
| Last hour | Labelled 3D volumes once, gallery, report | The report and the filled-in decision sheet, pushed. `check_design_data.py --final` passes |

- **Keep the GPU and the CPU both busy,** within what `launch` allows. While training runs, score and analyse.
- **Do not finish early.** If the timetable is done or the score stops rising, the time goes to being more certain, not to
  tuning the same number. Reserve list, in order:
  1. Repeat the main results with new random seeds and new splits. Do the winners stay the same?
  2. Train more and different models, so that more kinds of real mistake are covered.
  3. Add another outside dataset, then run the layer on it before changing anything.
  4. Search for failures: the 50 cases where the score is most wrong, sorted by cause.
  5. Try untested ideas from `2026-12-15-label-free-evaluation-techniques.md`.
- **Do not pad either.** A long job has to answer one of the 13 questions. Running the same thing for longer does not count.

## What tonight cannot settle

- The last 1 to 2% on 3D. The vote gives a nearly true answer for most of our unlabelled volumes, but only 7 have the real one.
- Why a rule works. Results decide which rules stay. A quick look by someone who knows the images, in the morning, is there
  to catch a rule that works by accident, not to approve each one.
- What the organisers score on the hidden lamella set. We report all three jobs.

## Open

- **Will, answered 15 Dec 22:25:** yes to the plan, with the priority order at the top. His draft now points here.
- **Fred, answered 15 Dec:** his literature review covers track 7 for lamella, not for vesicles or placenta. Rules, sources and what our data says:
  `workspaces/fred/overnight-plan-amendments.md`, section 5.
- **Organisers:** are the 3D candidates real model output or damaged copies?
