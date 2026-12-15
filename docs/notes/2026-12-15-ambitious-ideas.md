# Ambitious ideas to lift the submission

_2026-12-15, Will with Claude. Source: Will asked for brave, high-agency ideas; ranked against the judging notes
(`2026-11-30-event-rules-judging-past-winners.md`), the design (`2026-12-15-deliverable-hld-proposal.md`,
`2026-12-15-product-system-design.md`) and our results so far. Status: proposal for the 16 Dec 09:00 check-in, nothing
agreed or started._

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

## Suggested order (Will's Claude, not agreed)

- **Tonight:** off-the-shelf 3D models into Track 1 (#1), and conformal Accept on lamella (#3). Both are cheap, low risk, and fix
  real weaknesses.
- **16 Dec:** repair as the headline (#2), and book the expert timing test (#4).
- **17 Dec:** pre-register predictions (#5), an hour of polish before the deadline.
- **Only with a free person-day:** the agent loop for the agent prize (#6).

#2, #4 and #6 change direction or mean contacting people outside the team, so they need the team's OK.
