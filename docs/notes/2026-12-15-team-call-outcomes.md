# Team calls of 15 Dec: what we got wrong, what to test, what the mock-up needs

_2026-12-15, Yoel with Claude. Source: both team calls (16:16 and 17:04 UK, all four present) and a short one at 19:51, read from machine
transcripts, plus the comments on the proposal doc. Claims were then checked against our notes, Will's code and the
dataset pages. Three people shared one microphone, so who said what is uncertain in places. Status: complete; the
experiment list is a suggestion, not agreed._

**Audit, 15 Dec 22:00 (Will with Claude):** The repair numbers contain the truth (three-model vote: a 2.6-point gain). The physics checks' one-mask AUROC 0.89 mostly reflects how hard the image is (within-image part 0.66–0.72). Details: `2026-12-15-findings-audit.md`.

The team agreed the direction; this note holds what does not fit elsewhere: the call's claims that the data
contradicts, the experiments still worth running, and what the UI mock-up must show.

The agreed design is in `2026-12-15-deliverable-hld-proposal.md`, the decisions in `docs/decisions.md`, and tasks and
open questions in `AGENTS.md`.

## Four findings that change the plan

Will's final 3D results reached the repo at 18:13, as the second call was ending, so the call did not discuss them.

1. **The best signal is different on each dataset.** On lamella, image fit finds the proofread label (about 59%) and
   agreement does not (30%). On the 7 labelled 3D volumes it is the reverse: agreement ranks candidates very well
   (Spearman 0.89 to 0.99) and image fit is weak. So "the bad ones just agree with each other" holds for picking the
   proofread lamella label, not for 3D. The 3D candidates look like damaged copies of the answer, so agreement may do
   worse on real model outputs.
2. **Our best lamella signal does not work with one mask yet.** We agreed the tool must accept a single segmentation.
   Will's image fit learns each class from pixels where all 4 candidates agree, and scores only the pixels they
   dispute (`_fit_score` in `workspaces/will/sweep-lamella/signals.py`). With one mask there are neither. The 3D
   agreement signals need several masks too. **Updated 15 Dec, evening:** for *spotting a bad mask*, one lamella mask is
   enough. Physics checks alone (pieces, border smoothness, layout) reach AUROC 0.89, against 0.93 for agreement
   (`workspaces/yoel/pillar-combos/README.md`). On 3D nothing strong works on one mask yet: the best on vesicles is
   membrane thickness (0.42 to 0.44).
3. **The 3D continuity rule does not rank candidates so far.** On vesicles the slice-to-slice checks come out
   reversed or near zero. On placenta, piece counts and skeleton ends and branches do not separate good from bad, and
   "one connected piece" is unsafe: the true WL011 label has 525 pieces at half size. Continuity may still be useful
   to *mark regions* on the error map. Nobody has tested that.
4. **Damaging masks ourselves has not transferred.** Will's doubt on the call was right for our data: on vesicles the
   CNN scored 0.95 on damaged masks and 0.34 on the real candidates.

**Reading (Claude's, not agreed):** give each pillar the job it can do. Agreement ranks masks and spots bad ones when
there are several. Physics spots bad ones when there is only one (shown on lamella only). Image fit finds the
human-corrected lamella mask.

## Smaller corrections

- **"The 3D masks are just stacked 2D segmentations."** Not established. The tool Giorgia found,
  [volume-segmantics](https://github.com/rosalindfranklininstitute/volume-segmantics), trains a 2D model on slices
  along x, y and z, and at its medium and high settings merges predictions from all three directions. The dataset
  pages do not say which tool made our candidates. Treating 3D as "2D rules plus extras" is still a fair design.
- **"The same models made candidate 1 to 8 in every volume."** File numbers carry no model identity, so results
  cannot be pooled per model. Vesicles have 8 candidates per volume, placenta 10. Only placenta has 512 slices.
- **"DINOv2 is the main one, and is a biology CNN."** It is a general-purpose vision transformer, not made for
  biology. On lamella it scored 15 to 19%, below chance. Drop it.
- **"De-duplicating fixes shared mistakes."** It only removes near-copies, which helps on 3D. The lamella models are
  not near-copies, so it does little there.
- **"Proofread is one of the three models, corrected."** Likely but not stated for our files. Which model it started
  from may vary by image.
- **Dice** is the same thing as F1, in 2D and 3D. It needs something to compare with: the true answer, or the other
  candidates.
- **"5%, 10%, 20% review budget"** is the share of the queue an expert has time to read. We count how many of the real
  errors are in that share. It is not an importance level.
- **Can we use the hidden or public data to check ourselves?** No. The organisers hold the 169 test images, and using
  the public dataset to identify proofread labels is banned (brief note, "The rule on what we may not use"). Our own
  stand-in is the 37 holdout images, used once at the end.
- **Is the goal "find the human one" or "find the best one"?** Unresolved, and it matters: image fit is better at the
  first, agreement at the second (lamella sweep note). It is an open question for the organisers.
- **Where did the three pillars come from?** Claude's proposal, from the techniques survey (three kinds of evidence
  that fail for different reasons) and Will's idea of physics checks plus agreement. They were not derived from
  results.

## Evening call, 15 Dec

_Source: a partial machine transcript; who spoke is uncertain._

- **The product** is a project in the repo that any of us can run: load data, view results, work through a live review
  queue. It probably moves into the submission at the end.
- **The overnight run** is done by Will's Claude alone, choosing each experiment from the last results, without running
  out of memory.

## Experiments worth queueing

_The current plan, with the answers found since, is `2026-12-15-overnight-plan.md`. This is the list as it stood after the calls._

Suggested order. Will runs heavy jobs: push a script or a written prompt to your workspace and tell him.

1. **Image fit for one mask, all three datasets.** Learn each class from the mask's own interior, score the band
   around its edge. Compare with the 4-candidate version (58.3% on the same features). This decides whether
   single-mask mode is real.
2. **Do the marked regions contain the errors?** The review queue is the product, but errors caught at 5, 10 and 20%
   budget has been measured only on lamella patches (30% caught at 20%). Measure it for a disagreement map and for
   continuity breaks on the 7 labelled 3D volumes, as a spot check.
3. **Smallest set of rules.** Fred suggested trying all sets of three. For about 30 techniques that is 4,060 sets,
   cheap once scores are saved. **Lamella only:** the team rule is no automated search on the 5 and 2 labelled 3D
   volumes. Choose inside the 5 grouped folds and score on the fold left out, otherwise the best of 4,060 wins by
   luck. Include dropping one pillar at a time.
4. **Does damaged data help?** Test it on lamella, where real model errors and all the answers exist: train on damaged
   proofread labels from the dev folds, test on real candidates, with and without the damaged data.
5. **Accept, review and reject thresholds.** Plot quality against share accepted on lamella dev and choose from that.
6. **Vision model on disputed patches of 20 px or more.** Benchmark only, low priority.

Leave out black-box techniques. Anyone on the team should be able to explain each technique we keep in a sentence.

## What the mock-up must show

Purpose: the four of us could not picture what the user does, so Fred asked for a simulation with made-up scores.
Yoel is building it.

- **Flow:** load a case (image or volume, one or more masks), see the ranking with a score and a reason per pillar,
  see the case marked Accept, Review or Reject, open a Review case at its worst region, step through the flags.
- **Flags are ordered by importance,** which is not the same as the lowest score.
- **3D:** one score per candidate, flags scattered through the volume, disagreement highlighted, a small map to jump
  between regions.
- **The one-mask case** must look complete, without a comparison panel.
- **Borrow before building:** look at similar review tools, from other fields too, and copy their main features.
- **Clearly label made-up numbers** so none reach the video or summary.

Added on a second read of the transcripts (15 Dec, evening), including the short 19:51 call:

- **Three parts:** put data in, view the results, work through a live queue (19:51 call).
- **The queue is the main screen.** Lamella candidates match on over 99% of pixels, so the user's time goes on the bad
  1%. The good masks stay one click away.
- **The outcome is per case, not per candidate.** Accept means "use the best one we found". Reject can mean "take the
  image again". Review is the unsure middle and should not be the biggest group.
- **The tool points at problems, it does not fix them.** No mask editing.
- **Comparison may be something that appears, not the default** (an idea, not agreed): score each mask on its own, and
  bring in the comparison when the masks' scores differ a lot.
- **Show it to the challenge contacts** once it is usable, and let them try it.
- **Not settled on the calls:** what the expert does at a flag (confirm, dismiss, or something else), what happens to
  that answer, and what decides a flag's importance.

### The three outcomes are the routes of a closed loop

Both calls said this and Yoel confirmed it as the frame for the UI (15 Dec, evening). In an automated lab, an image is
taken, segmented, judged, and the judgement decides what happens next. Our tool is the judging step, which today is a
slow manual check.

| Outcome | Where the case goes | Who acts |
|---|---|---|
| Accept | The best mask is used. The loop closes | Nobody |
| Reject | Back to the start: take the image again (said on the calls), or segment it again | The microscope or the model |
| Review | To an expert, because the tool is not sure | A person |

What follows for the mock-up (Claude's reading, not agreed):

- **Review is a waiting place, not an end.** The expert's answer turns the case into Accept or Reject, and it carries on.
- **Show all three routes, with counts,** so a viewer sees how much work never reached a person.
- **The command-line tool gives the same decision as a file,** so a lab's own software can act on it.
- **A wrong Accept is the costly mistake,** because nobody looks at it. Set that cut-off strictly, and consider sending a few
  accepted cases to the expert as a check.
- **We build the judging step only.** Nothing is connected to a microscope, so the page must show the next step as a
  suggestion and the video must not imply more.

## Ideas raised and parked

- **Combine the best region of each candidate into one mask** (Fred, Will). Not what the brief asks, so an extra at
  most. There is room for it: on disputed lamella pixels a pixel vote is wrong 17.5% of the time, the best single
  model 29.7%, and a perfect pick per patch 8.6% (`2026-12-15-lamella-disagreement-patches.md`). The vote is
  flattered, because the proofread label is one of the voters.
- **One answer settles similar flags** (Fred). The 2025 entry DeepScan did this with its "teacher mode" and won a side
  prize, so it is a good second step for the UI.
- **Choose a different candidate per slice.** Rejected: a candidate is judged as a whole volume.
- **Building the rest of the loop** (re-segment or re-acquire after Reject, or use our score to train better models).
  Not built, but mention it in the summary and video. _(16 Dec: there is now a canvas that shows the loop with the real tool in it and the rest replayed: `shared/app/README.md`, "The loop".)_ How the loop shapes the UI is in "The three outcomes are the
  routes of a closed loop" above.
- **A fourth pillar: Claude with Valency MCP reading papers.** Not taken up. Valency is for our literature review.

## Prizes

Claude was asked what else we could enter. From the list in the event note, only Valency's needs extra work. Theia
("outstanding application of AI to microscopy") is the closest fit: last year's cryo-TEM vesicle entry won it. If all
four of us are students, the MSA student prize may fit too `[?]` eligibility not checked.
