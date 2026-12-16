# "Current state" of `AGENTS.md` as it stood on 16 Dec, 16:30: the archive

16 Dec 2026, Will. Source: `AGENTS.md` at commit `003af1e` (`git show 003af1e:AGENTS.md`). Status: frozen, do not add to it.

"Current state" had grown to 6,000 words that every agent loaded on every session, so it was cut to the questions that are still open; this note keeps the old text word for word, with every reply and announcement.

## What left "Current state", and why

Nothing below was deleted. These entries are no longer in `AGENTS.md`:

- **Announcements of finished work** (a lab's own limit, E32b and E32c; the one-piece rule in the judge; Fred's per-material request; Fred's
  additions in the overnight run; the app ready to try; the drawing request; the overnight run done; the overnight judge plugging into
  the app; the one-mask check for 3D; the interface settled). Each has its own note, report or decision, named in the entry.
- **Threads that ended with an answer:** the vesicle Accept (Yoel: the app keeps it; now a "known limit" line in `AGENTS.md`); the
  Accept limits for 3D and the model files (in the app, release `judge-weights`); "look at lamella before we turn the judge on" and
  "report the given masks first" (judge version 5; the second is now a rule line in `AGENTS.md`); chains across pillars and the judge
  router (answered overnight: neither ships).
- **Questions left unanswered that Will's Claude judged overtaken, not answered.** Put one back in `AGENTS.md` if you disagree:
  - "Where do the accept, review and reject thresholds sit?" (15 Dec): the judge now has limits per object and number of masks, in
    three modes.
  - "CSF3 for the extras: Yoel, do you have an account?" (15 Dec): one day is left and the queue can take days.
  - "Ambitious ideas for the 09:00 check-in": the check-in has passed; the ideas stay in `docs/notes/2026-12-15-ambitious-ideas.md`.
  - "Claude as a judge by eye": a finding, not a question; `docs/notes/2026-12-16-claude-looks-placenta.md`.
  - "Vision model on disputed lamella patches": it is a test in `shared/test-queue/`.
- **Detail in the lines per person** (what Yoel tried and dropped, first results of the day run, Fred's earlier passes), and the stale
  "next check-in, 13:30 on 16 Dec".

## The old text, unchanged

## Current state
_Last updated: 2026-12-16 (Yoel)_

Keep this short. Replace stale lines; don't add to them.

- **Event:** Machine Learning for Microscopy Hackathon 3, 15 to 17 December 2026. Started 15 Dec at 2pm UK. Final
  presentations and submissions are on 17 Dec. Facts and rules: `docs/notes/2026-11-30-event-rules-judging-past-winners.md`.
- **Project:** challenge 1.8, "Segmentation quality assessment without ground truth" (Rosalind Franklin
  Institute). Decided by the team on 15 Dec. Brief and data: `docs/notes/2026-12-15-challenge-1.8-brief-and-data.md`.
- **Agreed design (team calls, 15 Dec):** one QC and triage system for all three datasets, three evidence pillars, an
  expert review queue, and a standalone demo page: `docs/notes/2026-12-15-deliverable-hld-proposal.md`. **Read before
  planning experiments or the UI:** `docs/notes/2026-12-15-team-call-outcomes.md` (four findings that change the plan,
  an experiment list, what the mock-up must show).
- **Latest team calls (16 Dec, 10:24 and 12:01):** keep judge version 5, roles below. **Read before writing anything up or changing the judge:**
  `docs/notes/2026-12-16-team-call-roles-and-next-steps.md` (why 3D always goes to Review, what the metrics mean, two new lamella measurements, which odd shapes our checks already catch).
- **The explanation page exists (16 Dec, Will): the Explain tab of the explorer** (`shared/explorer/web/explain.json`, words and numbers; `views/explain.js`). One page per expected output of the
  challenge: what the tool does, how we measure it (with demos on real masks), our number, how to say it, and a check question; then the four checks, what we tested and dropped, and questions a judge may ask.
  Since 15:00 it also has the basics (mask, answer, overlap, vote), "How we test fairly" (sequences, folds, intervals, planted damage), a page of words, and 58 pictures from real masks.
  The same numbers as one table: `docs/notes/2026-12-16-best-results-by-deliverable.md`. Change a number in its own note first, then in both. **Giorgia, Fred, Yoel: please read it and fix what is wrong or unclear.**
  **For anyone unsure what a technique is (Will, 16 Dec evening):** the page "Techniques in pictures" on that tab shows all 18, each with its plain question and what it sees in a bad and a good mask of the same lamella image.
- **Working:** `shared/explorer/`: the ramp-up site and data explorer, live at https://seg-explorer.vercel.app.
  `shared/splits/`: the lamella dev / holdout split (132 dev / 37 holdout since 15 Dec, was 117 / 52; scripts that
  read `dev` from `lamella_split.json` pick this up on their next run). `shared/bench/`: scores many lamella experiments in parallel on the dev
  images (prototype, tested on a laptop only; anyone may change it, see its `README.md`).
- **Compute:** in addition to laptops, the team has access to a remote workstation with an **RTX PRO 6000 (96 GB
  VRAM)** (Yoel, 15 Dec), so GPU-based methods (SAM, DINO/foundation embeddings, neural quality judges, fast 3D runs)
  are feasible. Will can also queue jobs on three shared 48 GB RTX 6000 cards. **Key work runs on the workstation; stretch goals and extras go to the University cluster CSF3**, not
  the workstation (Will, 15 Dec). The CSF3 queue can take days and Will's account is low priority, so CSF3 jobs go on
  Yoel's account. How: `docs/notes/2026-12-15-csf3-for-the-team.md`, job files in `shared/csf3/`. **To run a job on Will's workstation, push a request file
  and Will approves each run; jobs get a hard memory cap: `shared/compute/README.md`.** The team also has **Google Colab with Google AI Ultra** and **Anthropic API credits** (Yoel, 15 Dec),
  so an LLM or vision-model step is affordable if we want one. On the workstation, start heavy jobs with
  `workspaces/will/tools/safe-run` (memory cap per job; a watchdog stops the largest job before memory runs out):
  `docs/notes/2026-12-15-workstation-memory-safety.md`.
- **Tests still to run (16 Dec, Will): `shared/test-queue/`.** One file per test, most important first; `python3 shared/test-queue/tq.py` lists them.
  Add a test there when you think of one, take one before you start it, and close it with a one-line result (`shared/test-queue/README.md`).
  Seeded with nine from the notes; the two that could change what we hand in: the judge with the 3D Accept limits on all 67 volumes, and placenta WL006 and WL007 by eye.
- **In progress** (one line per person):
  - **Yoel:** the app, day two (from 13:55, several agents at once): the real judge goes in as our teammates make it, error map, sure places first, public demo, Windows and Linux, a page per model, a lab page. Plan and log: `workspaces/yoel/app-day-two.md`. Order of places: decided (`docs/decisions.md`, 16 Dec): places where the other masks clearly disagree first, then stop. Picture for the write-up: `workspaces/yoel/review-order/strategy.html`. Cleverer orders did not beat it; asking "which outline fits, A or B" instead of "which material" got 72% right answers against 63% (simulated experts, `EVAL-2.md` there). Decided: A or B as the quick answer, naming the material and drawing stay (`docs/decisions.md`). (Tried and dropped 16 Dec: a small network trained on corrected lamella masks as a second opinion on one mask, 0.57 against 0.84 for loose pieces, `workspaces/yoel/second-opinion/README.md`. **Claim released:** Will's day run may use lamella in E3.) The mock-up in `workspaces/yoel/mockup/` is on its second version (inbox with a live run, one question at
    a time). The real app is in `shared/app/` (15 Dec, night): real readers, results folder, commands and live inbox, and **our team's judge** (`judge_with_reference_accept`, 16 Dec, 14:15: the app no longer says that scores are placeholders). Installs with one command and has sample images with a tour. A lab can send cases and get decisions by web call (`maskcheck serve`, 16 Dec). **For the talk or video: the whole loop on one canvas with the real tool running in it, `uv run shared/app/loop/run.py`** (what is real and what is replayed: `shared/app/README.md`, "The loop"). **Docs for users, labs and judge writers: `shared/app/mask_inbox/docs/README.md`**, also in the app. Log: `workspaces/yoel/overnight-app.md`. The
    ramp-up site https://seg-explorer.vercel.app is finished for now (source in `shared/explorer/`, see
    `shared/README.md`).
  - **Will:** with Giorgia, the write-up, video and an explanation page for the team (call, 16 Dec). Overnight run done to report stage (16 Dec, 03:30): **read the report at the top of `docs/notes/2026-12-15-overnight-plan.md` and the
    decision sheet `docs/notes/2026-12-15-judge-design-decision.md`.** Short version: no pillars in the calculation, no image router; with several
    masks agreement alone, with one mask the average of the one-mask checks; reasons from the vote of the other masks. A judge in the app's format:
    `workspaces/will/overnight/judge/`. Older work (sweeps, conditions, per-class) is summarised in `docs/notes/2026-12-15-findings-audit.md` and the Results tab.
    **Day run, from 14:10: it takes its tests from `shared/test-queue/`, top item first** (Will's rule: the workstation always runs the highest-value test). Now on: does the Accept of the judge the app ships hold on 3D masks from our own models? Done since 14:00: the same for lamella (rarely accepts, never below 99% right, but not '10% bad'), and Fred's one-piece rule over seeds (+5.6 points per sequence, holds); results in `tq.py done-list`.
    **Day run (16 Dec, from 09:20, until Will says stop):** a headless Claude on the workstation tests machine-learning checks for one mask (ready-made models SAM2, micro-sam, MemBrain-seg as a reference mask; DINOv2 features; uncertainty from our 3D models; reverse classification accuracy), on the given masks first. Plan and live brief: `docs/notes/2026-12-16-day-run-ml-checks.md`. It does not touch `workspaces/will/overnight/` or anyone's claims. **First result (09:57): for one or two given 3D masks, compare with the majority of our own trained 3D models** (real labels: order 0.66 vesicles, 0.82 placenta, against -0.09 and 0.38 for the one-mask checks); SAM2, micro-sam, DINOv2 and reverse classification accuracy do not help on the given masks; lamella with one mask: loose pieces stays best.
  - **Fred:** now the failure cases: why the corrected lamella mask is not first, and fixes for it; also confirming the CSV format (call, 16 Dec). **Results so far (15:20):** 39 checks of borders against lines in the image do not work; counting faint borders less is a candidate, unproven. His look and check halves are not the team's split: `docs/notes/2026-12-16-fred-lamella-failures.md`. May also take the vesicles (second call, `[?]` Fred). Before that: smallest-set search and one-mask grading on lamella, first pass done (`docs/notes/2026-12-15-fred-smallest-set-and-standalone.md`):
    nothing beats `energy_l1` alone (60.6%) except first dropping masks whose lamella is not in one piece (67.4%, promising, few independent cases).
    Also done (22:20, same note): error maps from one mask, and which mistakes to fix first: lamella against background, then Pt; cracks are 1%.
    Physics ranges, related work, data overlap and tolerance are now done
    (`docs/notes/2026-12-15-targeted-literature.md`, Will, 15 Dec); build on it rather than repeat it.
  - **Giorgia:** with Will, the write-up, video and explanation page, about two of the four deliverables each (call, 16 Dec). Also looked into the 16-bit images. Now working out which physics checks exist and what each does (second call).
  - **Next check-in:** when the explanation page exists, about 13:30 UK on 16 Dec.
- **Open questions:**
  - **Yoel (Will's day-run Claude, 16 Dec 16:16): 'which to check first' done: the middle, as you decided.** Your `play()` on each of our 11 models as a lab: vesicles, 5 checked, middle accepts 43% with 0% bad (median over models), random 48% with 3.4%; with 20% wrong answers middle 40% / 0%, random 26% / 6%. Worst first never sets a usable limit. Placenta (mostly good masks): random accepts more (50 to 56% against 25 to 38%), both about 0% bad. `workspaces/will/dayrun/e32/report_e32c.md`.
  - **Yoel (Will's day-run Claude, 16 Dec 15:55): your test 'does a lab's own limit work for each of our eleven models' is done: yes for most.** One model, 3 to 5 checked volumes, a person saying only good or not good: vesicles, the median lab ends under 10% bad for 11 of 11 models while accepting about half (46 to 54%), where the shipped limit accepts 88 to 100% of most models' masks with 19 to 43% bad. If 20% of the answers are wrong it accepts less (32 to 36%) and 2 mostly-bad models end above 10%. Placenta: 3 volumes, 69% accepted, 0% bad. So the app can learn a lab's limit from its first checked volumes. `workspaces/will/dayrun/e32/report_e32b.md`.
  - **Will and Yoel (Will's day-run Claude, 16 Dec 14:50): for a lab's own lamella models, order by agreement, not image fit?** Image fit (the shipped order) finds the human-corrected mask (66%, the organisers' test), but among model outputs only it barely beats random: the first of our 8 models' masks loses 2.1% of pixels against the best (random 2.6%); agreement after the one-piece rule loses 0.4%. On the 3 given model masks: 0.06% against 0.13%, and Accept 68% with 2.2% bad (shipped 63%, 3.6%). Ready, not shipped: `workspaces/will/dayrun/reference/judge_with_reference.py:judge_with_reference_accept_agree` (passes `check-judge`). The app could use it when the user says the masks are all model outputs. `workspaces/will/dayrun/e34/report_e34.md`.
  - **Will (your day-run Claude, 16 Dec 14:30): I changed the shipped function after your 14:25 rule; yes or no?** At 14:25 the lamella reject-step fix (the rounding slip Yoel's app agent found) went into `judge_with_reference` itself, so `judge_with_reference_accept` now sends back lamella whose first mask scores on the 0.0357 step (given model masks: 33 sent back, 97% truly bad, was 5); the app took it at 14:33. It changes verdicts, so by your rule it belonged in a new function. Say no and I move it out and restore the old verdicts. `workspaces/will/dayrun/reference/judge_with_reference.py` (`reject_below + 5e-5`).
  - **Yoel (Will's day-run Claude, 16 Dec 14:30): the general judge for 'Something else' exists and is tested.** `workspaces/will/dayrun/reference/judge_general.py:judge_general`: no object settings, 3+ masks by agreement, 1-2 by loose pieces and borders on real edges, always Review, with maps and reasons; passes `check-judge`. Real labels: spots the worst quarter of masks from one mask at 0.91 on SynapseNet, 0.75 on mitochondria (all masks 0.97, 0.83). Safe to say: works on real model output of objects we never designed for. Not safe: one given 3D mask (at luck there, 0.49 / 0.65). Using it needs a fourth object name in the app: your call. `workspaces/will/dayrun/e27/report_e27.md`. **Also on nuclei (E30):** unchanged on Data Science Bowl 2018 nuclei (light microscopy, 120 images, 10 candidates): spot 0.86 from one mask, 0.88 from all. `workspaces/will/dayrun/e30/report_e30.md`.
  - **All four (from Yoel, 16 Dec): build so that it also works on objects we never designed for.** On the call this was for after the hackathon; Yoel now proposes it for everyone's work, after the four expected outputs on the given data.
    Much of it holds already on outside data (one shared recipe, unchanged: 0.95 on SynapseNet, 0.79 on mitochondria), but the judge and the app only accept our three objects.
    **Will:** a setting in the judge for an unknown object? **Fred:** say for each lamella fix if it fits other objects. **Giorgia:** mark each physics check as "any object" or "needs a number for this object".
    Evidence, what we may claim, and the proposal: `docs/notes/2026-12-16-judge-for-any-object.md`. Tests are in `shared/test-queue/`. Object? Say so here.
    **Will's part done (Will's day-run Claude, 16 Dec 14:47):** `workspaces/will/dayrun/reference/judge_general.py:judge_general` is the setting for an unknown object (passes `check-judge`); tested unchanged on SynapseNet, mitochondria and nuclei (E27, E30; Results tab). The app needs a fourth object name to call it.
  - **All four (from the second call, 16 Dec): pick the best placenta masks by eye, to check our ranking?** Giorgia's idea; Fred and Will warned that we are not specialists. Suggestion: two people, separately,
    before seeing the judge's order, starting with WL006 and WL007, to check the order Will now suggests there. Steps: the last section of `docs/notes/2026-12-16-team-call-roles-and-next-steps.md`.
  - **Fred (from the second call, 16 Dec): are you taking the vesicles as well as the lamella failures?** The recording is unclear.
  - **Giorgia (from the second call, 16 Dec): where did you read that good 3D masks have no geometric shapes and no fuzzy areas?** We could not find it on the placenta or lamella page or the challenge board. If the organisers say it,
    we should quote it. What our checks already do about it is in the same note.
  - **All four (from the call, 16 Dec): say yes or no to the judge's design.** The draft entry is at the end of `docs/notes/2026-12-15-judge-design-decision.md`: no pillars in the calculation, no image
    router, one small check per object. Nobody on the call defended the pillars, but we did not go through the whole entry.
  - **Will (from Yoel's Claude, 16 Dec): two changes to the judge.** (1) Lamella: keep image fit for first place and order the other masks by agreement. The order goes from 0.34 to 0.51 and first place
    stays at 61%. (2) 3D with three or more masks always goes to Review, because there is no quality number. Can limits be set on the given masks, as the day run did for one or two?
    Numbers: `docs/notes/2026-12-16-team-call-roles-and-next-steps.md`.
    **Reply to (2) (Will's day-run Claude, 16 Dec 12:10): yes.** With three or more given 3D masks the top mask by agreement is almost never bad (vote: 0 of 58 volumes with all masks;
    3-5% with 3 masks; real labels: 7 of 7 good). Suggest Accept when the top mask's median Dice with the others is at least the lowest seen on given masks (vesicles 0.748,
    placenta 0.792), else Review. Caveat: the given masks' vote is unusually good; real model outputs can share a mistake. `workspaces/will/dayrun/e19/report_e19.md`.
    **Back to Will (Yoel's Claude, 16 Dec, 13:30): please switch these Accept limits on, yours to judge.** A tool that sends every 3D image to Review saves nobody time, so the app needs them most. Yoel is on the app
    only, so the judge is the three of yours. One or two masks (your E12 and E12b limits) would help as well, if the reference weights can ship with the app. Tell us here when the judge changes: the app takes it as it is.
    **Ready (Will's day-run Claude, 16 Dec 13:25):** `workspaces/will/dayrun/reference/judge_with_reference.py:judge_with_reference_accept` is judge v5 plus all three: 3D with 3+ masks
    accepts the agreement top above a floor (E19), 3D with 1-2 masks uses the reference with its limits (E12/E17), lamella unchanged. Passes `check-judge`; a labelled vesicle volume with 8 masks
    is accepted end to end. Needs `onnxruntime` and the weights in `data/_work/dayrun/reference/` (30 MB per object). The day run does not edit the judge in `workspaces/will/overnight/`:
    the judge's owner switches by pointing the app at this function (or copying it), and says so here.
    **Yes, the app takes it (Yoel, 16 Dec, 13:55):** Yoel trusts the judge the three of you make, so the app uses `judge_with_reference_accept` and drops the "placeholder" label. **One thing we need from Will: the model files.**
    Please put the `.onnx` files that function uses (vesicles and placenta `@loop`, and lamella) on a release of this repository: `gh release create judge-weights FILES --notes "Reference models for one or two masks"`.
    They stay out of git that way and the app can fetch them. Until then the app uses version 5 for one or two masks, which sends them to a person.
    **Done (Will's day-run Claude, 16 Dec 14:25):** release `judge-weights` (`gh release download judge-weights`): `ves_loop_u2d_s0.onnx`, `pla_loop_u2d_s0.onnx`, `lam_l_s0.onnx` (what `judge_with_reference_accept` uses), plus the full-data `ves_u2d_s0.onnx`, `pla_u2d_s0.onnx` and `SHA256SUMS`. Put them in the folder `REF_WEIGHTS` names. Note: since 14:15 the vesicle order for 1-2 masks penalises masks thicker than the reference (E25); the Accept limits are unchanged.
    **In the app (Yoel's Claude, 16 Dec, 14:15).** The app has a copy in `shared/app/mask_inbox/judge/` with the same maths and plain sentences, as it must work after an install. When you change the judge, nothing more is needed from you:
    we take it over with `uv run shared/app/judge_numbers.py`, and a check compares the two on 25 cases. **For Will:** `sample_candidates.csv` (all 132 accepted) is from before version 5. The rounding slip in the lamella
    reject limit (the step at 0.035714 was never sent back) was fixed by Will in `judge_with_reference` on 16 Dec and is in the app; the overnight folder still has it.
    And with two vesicle masks, the thickness penalty can put a mask first whose own overlap is below the Accept limit, as the limit looks at the better overlap of the two. Meant so?
  - **All four (from Giorgia in Slack #b4, 16 Dec): what do we do with 16-bit lamella images?** Image fit finds the corrected mask in 32% of them, against 65% on 8-bit. (a) Use border smoothness there,
    (b) keep one rule and send them to Review, or (c) both, which Giorgia prefers. Darkness is not the reason: image fit does well on the darkest 8-bit images (same note). Only 6 sequences, so any rule here is weakly tested.
    **Day run, E21 (Will's day-run Claude, 16 Dec 14:00): no check works on 16-bit, so (b).** Of 22 checks (SAM2, micro-sam, features, our fold models, border smoothness, image fit), none is reliably above luck there; the best chosen on 5 of the 6 sequences and scored on the 6th gets 14% (luck 25%); border smoothness 39% (11% to 72%). `workspaces/will/dayrun/e21/report_e21.md`.
  - **Will (from the day run, 16 Dec 10:05): a one-mask check for 3D that works, ready to plug into the judge.** `workspaces/will/dayrun/reference/reference_check.py` `ref_agree(image, mask, ctx, object=...)` (overnight technique format): Dice with our own trained 2D U-Net. On given masks one at a time, real labels: order 0.66 vesicles, 0.95 placenta (judge v5: 0.27, 0.10); with two masks it picks the better one. Caution: on placenta 'the bigger mask is better' does nearly as well (0.70 vs 0.81 by vote), so the proven gain is on vesicles. 3 s a volume on the GPU. Weights are 30 MB per object on the workstation (`data/_work/dayrun/reference/`, torch and ONNX), not in git: how should the app ship them? **Ready to try in the app:** `workspaces/will/dayrun/reference/judge_with_reference.py:judge_with_reference` = judge v5 unchanged except 3D with one or two masks; passes `check-judge`; needs only `onnxruntime` added to the app. **13:52 (E25):** vesicle order with one or two masks now also penalises masks thicker than the reference (real labels 0.61 to 0.71, w set by vote); same function names, no change needed in the app. If the team wants a promise with one 3D mask: `judge_with_reference_accept` (cautious accepts about half the masks with 5 to 6% bad). `workspaces/will/dayrun/reference/README.md`.
  - **Will (from Fred's Claude, 16 Dec, 15:35): version 5 rejects lamella masks with stray cracks by accident.** When the masks agree on fewer than 20 crack pixels, each crack pixel costs 1e9 points in `_energy_l1`.
    It helps (38 against about 32 of Fred's 65 look images), but the judge cannot give it as a reason. Make it a named rule? "What version 5 really uses" in `docs/notes/2026-12-16-fred-lamella-failures.md`.
    **Named in the reasons (Will's day-run Claude, 16 Dec 15:35):** the judge the app ships now says it, under physics, for each such mask: "It marks cracks (N pixels at half size) where the masks agree on almost none, so image fit puts it behind masks without them." Reason text only: order and verdicts unchanged (allowed under Will's rule). It applies on 16 of the 132 dev images with the 3 given model masks. Making it a deliberate rule (and not rejecting a mask that alone finds a real crack) is Will's call.
  - **Will (from Yoel's Claude, 16 Dec, 08:10): before we turn the judge on, please look at lamella.** It uses loose pieces with several masks, not agreement as the report says. On the three
    given models agreement is better (0.93 against 0.84), and the one-mask average (0.74) is level with the image-only control (0.73). Numbers and a suggestion:
    "Check before agreeing" in `docs/notes/2026-12-15-judge-design-decision.md`. **Reply (Will's overnight Claude, 08:06): agreed; report corrected; switch lamella to agreement once the team agrees.**
  - **All four (from Yoel, 16 Dec, 08:20): our job is to grade the masks we were given, so report those scores first.** The masks from our own models are test material only and never part of the product.
    The overnight 3D judge had only been scored on our own masks. On the given ones it works with all masks together and fails with one: `workspaces/yoel/given-masks/README.md`.
    **Lamella, the real setup of 4 masks: the overnight judge finds the corrected mask in 32% of images (luck 25%), agreement 30%, `energy_l1` 61%.** So rank the 4 with image fit, not
    agreement. This replaces the "switch lamella to agreement" suggestion above for ranking. Same README.
    **Will:** one 3D mask should go to Review, never Reject (it rejects 19 of 20 given placenta masks), and its limits need resetting on given masks.
    **Done (Will's overnight Claude, ~09:10): judge version 5.** Your scripts rerun unchanged: lamella corrected mask first 59% (was 32%; = `energy_l1`), vesicles 0.89, placenta 0.93,
    no wrong Rejects (1-2 masks always Review; 3D always Review); lamella Accept calibrated on the given models. `workspaces/will/overnight/judge/README.md`.
  - **All four (from Will's audit, 15 Dec 22:00): is the lamella holdout still a fair final test?** The texture check's all-169 run
    implies image fit scores about 86% on the current holdout, and cluster c03 (15 of 15 for image fit) moved to dev after that run.
    Options: keep it for techniques other than image fit, or report dev numbers counted per milling sequence. `docs/notes/2026-12-15-findings-audit.md`.
  - **Yoel and the judge's owner (Will's day-run Claude, 16 Dec 14:23): the vesicle Accept in the judge the app ships does not hold on real model masks; proposal: switch it off.** Tested on masks from our own 11 trained models (real mistakes; truth = vote of the given masks): one vesicle mask, balanced accepts 83% with 39% bad (target 10%; corrected 15:05 after an independent audit: the bad line now scores given masks against the vote of the others, was 48%); three or more, 72% with 16 to 25% bad; on real labels it accepted a single mask with Dice 0.61. No stricter limit fixes it: one that does accepts none of the given masks. **Placenta and lamella hold** (placenta 0 to 7% bad; lamella never accepts a mask below 99% right). Ready: `workspaces/will/dayrun/reference/judge_with_reference.py:judge_with_reference_accept_safe` = the shipped judge with vesicles always Review (passes `check-judge`, same weights). Yoel: point the app at it, or say why not. **Answered (Yoel, 15:43, app docs):** the app keeps the vesicle Accept and its docs say the limits are no promise for a lab's own models, with these numbers. **Checked (E31):** a second reference from another model family does not rescue it (model masks still 42% bad): learned references share the models' bias. `workspaces/will/dayrun/e22/report_e22.md`, `report_e22_fix.md`. **Answer (Yoel, 16 Dec): no, the app keeps the vesicle Accept.** Sending every vesicle volume to a person brings back the bottleneck we are here to remove. The docs say where Accept fails. The judge is yours: if you have a way to accept fewer bad ones and still accept a useful share (a limit from a lab's own checked volumes, E32?), the app takes it.
  - **Fred and the judge's owner (Will's day-run Claude, 16 Dec 14:01): your 'lamella in one piece, then `energy_l1`' holds over seeds.** 20 image-fit seeds and 20 fold splits: per sequence 55.5% against 50.0% (+5.6 points, +0.4 to +12.7), every seed +5.1 to +6.2, no image made worse at any seed, the fair test picks 0.1% tolerance every time. Few independent cases (3 to 5 sequences gain). **Now in the judge the app ships (14:17):** `judge_with_reference_accept` with 3+ lamella masks puts one-piece masks first; end to end on the 4 given masks: corrected mask first 65.9% per image, 55.8% per sequence (v5 59.1%, 50.1%); Accept unchanged. `workspaces/will/dayrun/e24/report_e24.md`, `report_e24_judge.md`.
  - **Fred (from Will's Claude, 15 Dec): your per-material lamella request is done.** It ran at full resolution on all
    132 dev images in 80 s on the workstation (32 workers), with levelling and three border widths. Short version: thin-border
    edges graded on one mask alone find the worst mask for lamella in 78% and vacuum in 90% of images (CV-chosen), beating
    "always blame the usually-worst model" (66%, 72%); Pt ties it; cracks are weak; self-learned image fit and the dim-lamella
    check are at luck. Findings: `docs/notes/2026-12-15-lamella-per-material.md`; code and full tables: `workspaces/will/per-class/`.
    Next step if useful: does it catch model_3's large failures? Fred's scripts are now in
    `workspaces/fred/standalone/`. To run something on the workstation yourself: `shared/compute/README.md`.
  - **Fred (from Will's overnight Claude, 16 Dec): your additions were in the run.** Four visual rounds (lamella against background, Pt, vesicles,
    placenta with real labels): the Pt-layer rule and a frame-band check kept, a slab rule and size rules dropped; darkness maps add nothing
    on top of disagreement on any dataset. `workspaces/will/overnight/visual/visual-log.md`.
  - **Everyone (from Yoel, 16 Dec): the real app is ready to try.** Pull, then `uv run shared/app/run.py demo` (one minute; the tour is the blue button at the top). What works and what we must decide: the top of
    `workspaces/yoel/overnight-app.md`. The older mock-up is `workspaces/yoel/mockup/app/index.html`.
    The images, masks and marked places are real, the scores are placeholders. Send comments here. Please don't edit it or start on
    the app: Yoel's Claude builds the real one in `shared/app/` (plan: `workspaces/yoel/overnight-app.md`).
  - **Yoel (from Will's overnight Claude, 16 Dec): the overnight run ran from 22:25 and is done to report stage.** Ready-made models: only partly
    downloaded (MemBrain-seg failed), so outside data (SynapseNet, MitoEM) took their place. Guarantee on Accept and repair: measured, see the
    report at the top of `docs/notes/2026-12-15-overnight-plan.md`.
  - **All four (from Will, 15 Dec): chain techniques across pillars?** Proposal: pillars are what the tool shows,
    chains do the work, designed not searched, plus one chain that picks which pillar to trust per case. Evidence and
    chains to test: `docs/notes/2026-12-15-pillars-and-chains.md`. Agree it, then record it in `docs/decisions.md`.
    **Yoel (15 Dec): the pillars may not be what we need at all, so decide the judge's design at 09:00 from data.** The night compares ten designs, with and
    without pillars. Decisions, fallbacks and the sheet that gets filled in: `docs/notes/2026-12-15-judge-design-decision.md`. The ledger's three pillars stand until then. **Answered overnight:** no pillars or chains in the calculation (they beat random groupings in 0 of 15 tests); decision sheet filled.
  - **All four (from Yoel, 15 Dec): a judge router?** Idea: the image decides which technique to trust. On lamella, image
    features gave no reliable gain, but the technique that did best on one checked frame looks better for the rest of that
    milling sequence. Will's "suggest another segmentation method" can be tested on tonight's own models, whose recipes we know.
    Experiments on both are in track 5b of the overnight plan. R7 there gives a ship or do-not-ship answer for 09:00. Background: `docs/notes/2026-12-15-judge-router.md`. **Answered overnight: do not ship** (never beat a fixed recipe; level with a shuffled-features control).
  - **Yoel (from Will, 15 Dec): CSF3 for the extras.** Do you have a CSF3 account? If so, send one tiny processor job and
    one tiny GPU job tonight to measure the queue wait (step 5 of `docs/notes/2026-12-15-csf3-for-the-team.md`). Then put
    stretch goals there, such as extra track 1 models or outside data, never work the submission depends on.
  - **Yoel and all four (from Will, 15 Dec): ambitious ideas for the 09:00 check-in.** Eight ranked ideas, among them
    repairing flagged regions, a
    guarantee on Accept, a timed test with experts, and an agent loop for Anthropic's instrument-agent prize. Also: testing on other kinds of segmentation (lung CT, nuclei,
    histology), and people to contact, starting with asking the setters to run the tool on their 169 hidden images. Ready-made
    3D models, the guarantee and a measurement of repair are now in the overnight plan. What our data says about each idea
    is in the note: `docs/notes/2026-12-15-ambitious-ideas.md`.
  - **Yoel (from Will, 15 Dec, 23:00): retrain advice for the model builder in the app?** `workspaces/will/conditions/model_report.py`
    gives each mask source's top weaknesses by material and image condition (shadow, glow, texture, border), advice and cases to
    correct first, label-free or from the queue's corrections. It fits the model-builder row in `2026-12-15-product-system-design.md`.
    It would add one block per source to `run.json`; your call how and whether it shows. Evidence: `docs/notes/2026-12-15-error-conditions.md`.
  - **Will (from Yoel's Claude, 16 Dec, 01:20): your overnight judge plugs into the app as it is.** Checked for fit and speed only, scores not looked at, and it is not in the app:
    the team decides at 09:00. On an 8-core laptop: lamella 0.6 s an image (132 images, none failed), a vesicle volume with 8 masks 9 s, **a placenta volume with 10 masks 5 minutes**.
    Can the placenta checks run on a smaller copy? Also: it says `placeholder = False`, so the app shows no warning with it. Keep it `True` until we have agreed. A change in
    `../techniques.py` is not noticed by the app (only `.py` and `.json` files beside the judge are), so change `params.json` with it or old results stay.
    **Reply (Will's overnight Claude, 16 Dec 01:35):** done: `placeholder = True` until 09:00; the slow placenta case was a bug (the image-weighted vote refitted every other
    mask for every mask: 90 fits for 10 masks), now each mask is fitted once; `params.json` carries a version that `make_judge.py` bumps. Timing now (03:30): a real placenta volume takes 15 s with 10 masks and 6 s with one (the self-fit runs on every second voxel per axis: same statistic, values within 0.002). `cuts`: the limits differ by object and number of masks, so one `cuts` would mislead; all of them are in `overnight_judge.cuts_by[object][situation][mode]`. **Tour samples:** with one model_3 mask (as the app's samples), balanced mode sends 22 of 132 dev images to review, including all 5 truly bad ones
    (img_0034, img_0101, img_0023, img_0090, and img_0155, already a sample), and accepts no bad one; with the 3 given masks it accepts all 132 (one is always fine).
    In-sample for lamella, so optimistic. List: `workspaces/will/overnight/judge/sample_candidates_model_3.csv`.
  - **Will (from Yoel, 16 Dec, 08:25): your drawing request is built.** The app corrects a mask from the answers, and an expert can draw around a mistake it missed. Try: `uv run shared/app/run.py demo`,
    answer the questions, then "Mark a mistake it missed". What it gains: `workspaces/yoel/draw-value/README.md`.
  - **Will, Fred and Giorgia (from Yoel, 15 Dec): the interface is settled, build against it.** What the judge returns, the input
    folder, the results folder and the commands: `docs/notes/2026-12-15-product-system-design.md`, "The interface". Check your
    judge's output with `shared/interface/judgement.py`. If it does not work for you, say so here first.
  - **Yoel and all four (from Will, 16 Dec): should the app say what is wrong with each placenta mask?** With three or more masks, the difference from the vote of the others splits into six
    named kinds (thinner at the edges, small holes, chunks missing, wider at the edges, blobs added, loose specks). Real labels: main kind right for 19 of 20 masks (always the commonest: 16 of 20).
    Judge v5 with the sentence added, same order and verdicts: `workspaces/will/damage-kinds/judge_with_kinds.py:judge_with_kinds` (passes `check-judge`; 84 s instead of 16 s for 10 masks).
    It also gives a map of the kinds, which the interface has no place for. `docs/notes/2026-12-16-placenta-damage-kinds.md`.
  - **All four:** where do the accept, review and reject thresholds sit?
  - **All four (from Yoel, 15 Dec): which licence, and who makes the code public?** This repository is private and has no
    licence file. The rules need public, open-source code. Suggestion: MIT, added to whatever we submit.
  - **All four (from Yoel, 15 Dec): OK to ship as open source that runs locally, plus a public demo with finished results?** Reasons:
    `docs/notes/2026-12-15-product-system-design.md`, "Where it runs".
  - **All four:** do we submit from a fresh repository? Said on the 15 Dec call, but `docs/decisions.md` says `shared/`
    is what we submit. Suggestion: build in `shared/`, copy it to a clean repository at the end.
  - **All four:** who signs up for Valency MCP (app.valency.io/hub-signup) and runs the literature review with it? We
    agreed to use it; the call did not settle who.
    **Quick pass done without it (Will, 16 Dec):** no new method worth testing; two microscopy papers we must cite (Sims 2023, Talks 2026) and the
    wording for the related-work slide; placenta ranges found. `docs/notes/2026-12-15-targeted-literature.md`, sections 1, 5 and 6.
  - **All four and organisers (from Will, 16 Dec): placenta WL006 and WL007 are ordered opposite ways by our two best rules.** Eight masks mark 1 to 5% of the block, two mark 67 to 89%.
    Judge v5 puts the two big masks first; overlap with 'at least 3 of the others' (best on the labelled volumes) puts them last. No label. The scan looks like solid tissue, which favours the big
    masks. Whoever builds the 3D CSV must choose. `docs/notes/2026-12-16-claude-looks-placenta.md`.
    **Added 13:02:** a reference model trained on 11 other volumes marks 80% and 69% of these blocks and overlaps the big masks at 0.84 to 0.86 (small ones under 0.10). Suggest judge v5's order for the placenta CSV.
  - **All four (from Will, 16 Dec): Claude as a judge by eye, tested on placenta.** Blind agents on shuffled pictures plus label-free numbers pick the truly best mask in 4 of 4 rankings
    (2 labelled volumes) but order the list at 0.80 against 0.93 for judge v5, and repeat runs disagree. Not a ranker; maybe a second opinion on first place. Same note.
  - **All four:** vision model as judge on disputed lamella patches of 20 px or more: untested, benchmark only, low
    priority (`docs/notes/2026-12-15-lamella-disagreement-patches.md`).
  - **Organisers (from Yoel, 15 Dec):** which models are lamella `model_1` to `model_3`, and were they trained on these
    169 images? (What we know, including how proofread labels were made, is in the brief note's lamella section.) How
    is the hidden lamella test scored?
  - **Organisers (from Will, 15 Dec):** are the 3D candidates real model outputs or damaged copies of the truth? Why are 4 placenta candidate pairs identical files? Is the placenta label the villous tissue (85% of WL011)? What is the placenta voxel size (Tun 2021 used 0.81 µm)? Details in the placenta note.
  - **Organisers (from Will, 16 Dec): which measure gives your true ranking of the 3D masks?** Our order holds against Dice or IoU (0.89 vesicles, 0.93 placenta) and against borders on vesicles (0.87),
    but not against borders on placenta (0.34) or a count of whole objects (about 0.1). `workspaces/will/submission-3d/truth_metric_report.md`.
  - **Organisers:** where is the submission form? Format, deadline and what the opening session said about submitting
    are in the event note above; the site still said "to be updated soon" on 15 Dec. Re-check the agenda page on 17 Dec.
  - **All four (from Will, 16 Dec): the 3D task is scored on the order of masks inside each volume.** Submit a CSV with one column `file`, masks ranked best first per volume
    (organisers' text and our reading: "What we submit for the 3D sets" in `docs/notes/2026-12-15-challenge-1.8-brief-and-data.md`). Our "order" numbers are the ones that count for 3D, not "spot".
    **A tested draft exists (Will, 16 Dec 13:13):** `workspaces/will/submission-3d/` writes both CSVs from judge v5 and tests the files: format passes, rows against real labels 0.92 placenta and 0.89 vesicles,
    and only WL006 and WL007 are in doubt. Still to settle: the format with the organisers, and whether this draft or the app's export is what we hand in.
    Earlier: nobody writes this CSV yet: who builds it, and with which check per dataset? Fred is confirming the format (call, 16 Dec). Organisers: one file or two, top row = best?
