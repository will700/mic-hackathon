# The script of our video

_2026-12-17, Yoel with Claude. Source: the team call of 17 Dec, steers from Yoel and Fred the same day, and how each of us explains things on our calls of 15 to 17 Dec. Status: rough first draft to read aloud and change. About 330 words, about two minutes at a normal pace. The organisers ask for about 2 minutes (submissions page and their message of 17 Dec); the form itself says "2–3 minutes max", so a few seconds over is fine (all checked again on 17 Dec)._

Change any line that doesn't sound like you; keep the numbers and the limits as they are.

**One sentence, one picture (Yoel with Claude, 17 Dec, 16:00).** Each sentence is on a line of its own now, and each has its own picture that starts with it (`shared/video/words-and-pictures.md`). So a sentence can be recorded, moved or cut alone. **If our real voices take more than two minutes, cut these first, in this order:** the GitHub line of part 2, then the "strict test" line of part 4. The lines of parts 1, 2 and 4 changed a little: the audience is scientists, so nothing basic is explained (Yoel), the judge's outputs are named (the brief asks for the ranking), and Will's dial now says what it shows. Numbers as before. Checked on the 132 dev images: a vote puts the corrected mask first in about 30% (29 to 34%), the fit to the image in 61%, guessing 25%; where two models are wrong, they are wrong in the same pixels far more often than by chance (median 190 times), so "correlated errors" is right.

**Changes from the review of 17 Dec (Will, Fred and Yoel; notes shared by Yoel; made by Will with Claude, ~15:45):** part 1 now opens on "how do you know which segmentation models are good?", asks "which is best?" instead of "which one was corrected by a person?", and says before the 3D part that the question comes up in 2D and 3D on every microscope and sample; Fred's lines are more technical (correlated errors, weighted consensus, a brightness and texture model per material), and every line was tightened again to stay under 2:00; the vesicle scores and the image-fit film are out of part 2, the 2D scores stay. In the edit: the techniques film stops after the lamella bars, 2b shows the simple judge v7 picture, and a "Literature review: Valency" line sits under the 40 papers.

**Cut to 2:00 (Will with Claude, 17 Dec, ~15:10; Will: "2 min limit").** The words alone needed about 3:00 at 2.7 words a second, so every part is shorter. Gone: the surf-society line, the volumes line (2c, the 3D order is in part 4), "Big pretrained models ... hadn't seen", "a lamella has to be one piece", the verdict and error-map sentence of 2b (part 3 shows both), "You choose how careful it is" (the dial shows it) and Fred's part 5 line. Yoel's part 3 is unchanged (his film is fixed). The old wording is in git history (`git log -p` on this file). Put back a line only if another goes: `node build.mjs` in `workspaces/fred/video/` prints the total.

**What changed since the skeleton:** Fred's two parts are one, the search first and then the three questions that survived it. The results show a choice of how careful to be, and not one score (Fred). The end says that people stay in, and that the step from redrawing to clicking is the point (Fred).

**Who films and makes what, and what is still to settle:** the shared plan, https://claude.ai/artifact/Vn3oPz5tDU6FDy42ZGgKUD (opens once Yoel has shared it). The words stay here.

## Script

### 1. Us, then the problem (Giorgia)

*On screen: four windows join a call, two by two. Under each face a caption fades in as that person says their name: name in bold, then degree and university. All four stay up until "we built [NAME]" and a moment after, about five seconds, so they can be read.*

| Caption | Second line (Yoel's idea, 17 Dec). `[?]` each of us: correct your own |
|---|---|
| **Giorgia Riley** | PhD [Intelligent Earth], University of Oxford |
| **Fred Levy** | 3rd/final year Physics, Manchester |
| **Will Talbott** | PhD [electron ptychography, sarah haigh group], University of Manchester |
| **Yoel Gal** | BSc Computer Science, Manchester | + software engineer at startup

*Added in editing (HyperFrames), not while recording. When you film, sit so that the bottom fifth of your window is empty, and turn off the names that the call itself shows.*

**GIORGIA:** Hi, I'm Giorgia.

**FRED:** Fred.

**WILL:** Will.

**YOEL:** Yoel.

**GIORGIA:** In three days, we built a tool called Grounded.

**GIORGIA:** We built it for three kinds of microscopy data, in 2D and 3D.

*The three kinds of data side by side: lamella, vesicles and placenta. Then cut to one lamella image and its four masks.*

**GIORGIA:** Automated segmentation models save us labelling by hand.

**GIORGIA:** But with no ground truth, how can we trust the segmentation output?

**GIORGIA:** Here are four masks of one FIB-SEM image.

_Giorgia: say "fib sem", with FIB as one word, not F-I-B (Will, 17 Dec). Ask Will if anything about this line is unclear._

**GIORGIA:** Which one is best? It's hard to tell.

_Changed 17 Dec, ~20:45 (Will): the line about the three kinds of data, with its picture, now comes straight after "we built a tool called Grounded" and not at the end of part 1; part 1 ends on "Which one is best? It's hard to tell." (before: "Which is best?")._

### 2. How it judges (Fred)

_Changed 17 Dec, ~14:40 (Will: "techniques oversimplifies what we tested and what the judge does"). The old version said we kept "three questions"; in fact most of what we ran on lamellae did no better than guessing or fell apart on new data, the vote that fails there works on volumes, and the judge is a different recipe for each object. Giorgia's opening kept. About 170 words, so about 65 s against 23 s before: see "If it runs long" below._

*On screen: `2a_techniques_manim` (29 s, Manim): the 40 techniques as papers, the 219 experiments as dots over three days, then the 40 in their 8 families (two greyed: they need the model, or two halves of the data), then a bar for each thing we tried on the lamellae, coloured kept, dropped or left out, then the vote again on vesicles, then the recipe per object.*

**FRED:** Using Valency, we reviewed forty published methods for scoring a segmentation.

**FRED:** Then we ran over two hundred experiments, testing these methods alone and combined on our data.

**FRED:** One example finding: on our 2D lamellae, image fit is the best check: it learns what each material looks like where the masks agree, then scores each mask where they differ.

**FRED:** Another example finding: on our 3D vesicles, STAPLE, a weighted vote, works best: each mask is compared with a consensus of the others.

**FRED:** For more detail on all forty, check out our GitHub.

**FRED:** Grounded combines several checks for each kind of data, and gives a ranking, an error map and a verdict.

_Changed 17 Dec, ~20:30 (Fred's review of Will's 2:12 film; Fred with Claude): Giorgia says "Automated segmentation models" and "how can we trust the segmentation output?"; Fred's experiments line says what they were ("testing these methods alone and combined on our data"), and the caption under 219 says the same in place of "on our own compute". In `scenes.html` (2b): the footnote "Copies of a mask are judged once. With one or two masks, a person decides." is gone, and the third verdict reads "Needs human review" in place of "Ask a person". Still open from Fred: the image-fit finding at 0:35 looks basic, is it the best way to show the judge? And the wording of 4b (1:46), to come back to._

_Changed again 17 Dec, ~18:00 (Will's second pass): the audits are out (not clear what they are); the 219 experiments come first and the two techniques are given as findings of them; a new line points to `docs/methods-reviewed.md` (all 40 methods, their papers, and where each fits), while the papers flick past._

_Changed 17 Dec, ~17:00 (Will and Fred's review of the 1:59.9 film; Will with Claude; a draft until Fred has said the lines). The bars 25 / 31 / 61 and "a majority vote barely beats guessing" are out: one dataset of three, dev images only, and they read as a promise; part 4 has 68 against 25 on held-back images. In their place: one technique that works on our 2D data and one on our 3D data, about the same time each, each with the paper it builds on (image fit: Zhang et al. 2008, CVIU; the vote: STAPLE, Warfield et al. 2004, IEEE TMI; both checked against Crossref and against `judge/v7/checks.py` and `volumes.py`), and worded as "on our data". The judge is no longer described as one technique. "Four independent audits": `docs/notes/2026-12-15-findings-audit.md`._

*On screen: `2a_judge_volumes` (17 s, Manim, volumes in 3D): eight vesicle masks around a vote, their scores and the true scores; ten placenta masks with their weights, the copy that counts once; two masks and a question mark.*

**If it runs long:** drop the volumes line and its clip first (the 3D order is shown in part 4), then "Big pretrained models ... hadn't seen". The clips are longer than the voice: play them faster, or cut `2a_judge_inside` to its steps 2, 3, 5 and 6.

### 3. The tool (Yoel)

_Changed 17 Dec, 14:40, after Fred and Giorgia watched the first film and Yoel agreed: less of the app's screens, large pictures, the mask and its error map side by side, drawing as well as A or B, and an export instead of a closed loop. Draft until Yoel has said the lines aloud._

*On screen: one film, 21.5 seconds, with no captions burnt in. Yoel as a round picture in the bottom left corner: it covers nothing that matters.*

**YOEL:** So this is the actual tool.

**YOEL:** It checks every mask you upload.

**YOEL:** Then good ones get accepted, bad ones rejected, and the rest are held for your review.

**YOEL:** Here's a mask, as well as its error map: red indicates areas that are probably wrong.

**YOEL:** You can pick A or B, or draw around the mistake yourself.

**YOEL:** Then export the result, or plug it straight into your autonomous lab.

_His own words, changed by him on 17 Dec, 16:15. The times in the table below are those of the first version: the film follows the voice now (`workspaces/fred/video/cues.json`). "Upload" is his choice. Nothing is really uploaded, and part 5 says that images never leave the computer, so "every mask you give it" is the safe way to say it._

| Starts | Line | On screen |
|---|---|---|
| 0.0 s | So this is the actual tool. It checks every mask you give it | The real app works through our 132 dev images, and each small picture gets the colour of its result (sped up, and the film says so) |
| 4.3 s | Good ones get accepted, bad ones rejected, and the rest for your review | The pictures settle into three rows, which light up one after the other: 85 accepted, 9 rejected, 38 for review, worst first |
| 9.0 s | Here's a mask, as well as its error map: red indicates probably wrong | The first of the 38, `img_0130`: its mask, then the error map beside it, then both closer |
| 13.6 s | Pick A or B | Two large pictures, a click on A |
| 15.1 s | or just draw around it | A line drawn around the whole mistake in the real app, then the mask it brings up |
| 17.7 s | Then export the results, or plug it into your autonomous lab | Export to checked masks. The lab's own microscope and model are dotted, as that part is not ours |

The film is in the repo: `workspaces/yoel/part3-film/yoel-part3.mp4` (21.5 s, no captions, no sound). `yoel-part3-words.mp4`, on his laptop, is only for him to read from while he records. How to make it again, or move the cuts to his voice: `workspaces/yoel/part3-film/README.md`. The ranking is not in this part any more, so it needs a clear picture in part 2, under Fred's "it ranks them": the brief asks for it.

### 4. Results (Will)

*On screen: two masks on top of each other, zooming in until the few different pixels show. Then 68 against 25.*

**WILL:** The masks we're evaluating agree on 99% of pixels, so we're hunting tiny mistakes.

**WILL:** And only first place counts: second best scores zero.

**WILL:** On 37 new lamella images, it ranks the best of four masks first 68% of the time.

*A dial: cautious, 19 of 37 accepted, 0 bad. Balanced, 26, 1 bad. Lenient, 28, 2 bad. Then small: "3D order 0.98 and 0.96, on 5 and 2 labelled volumes".*

**WILL:** The user picks one of three modes to suit their data: the most cautious accepted 19 of 37 masks, and all 19 were good; the most lenient accepted 28, and 26 were good.

_Changed 17 Dec, ~19:30 (Will's fourth pass): the judge is not "the best check for each dataset": that made it look like a choice of three. It combines several checks for each kind of data, and the picture names them (lamella: image fit, borders on image edges, one piece and no holes; vesicles: STAPLE with six or more masks, middle overlap with three to five; placenta: a vote weighted by image fit; copies judged once; with one or two masks a person decides). The three modes are "picked by the user to suit their data". The maths olympiad line in part 4 is out (Will); in its place, why 68% is a hard score: "And only first place counts: second best scores zero." The picture is the best mask beside the second best of the same dev image, with the pixels that differ lit up._

_Changed 17 Dec, ~18:40 (Will's third pass): the techniques are named (image fit; STAPLE, and so "3D vesicles", as the placenta vote is weighted another way); the maths olympiad champion is back, in place of the "strict test" line; the dial counts the accepted masks that were good (19 of 19, 26 of 28); the end is "give it a go". **Yoel's parts 3 and 5 are his own recording now** (`workspaces/yoel/recording/`), so his lines are as he said them: only the caption under "The error map" is new ("The shade of red shows how likely it is wrong"), laid over his film in the edit._

_Changed 17 Dec, ~18:00 (Will's second pass): "held back" is now "new" (37 lamella images not used to build the judge, scored once when it was final). "Guessing gets 25" is out; in its place why the test is strict: only the best of four near-identical masks counts, and the judge's first pick has 0.118% of pixels wrong on average (95% range 0.045 to 0.204%, same note). The dial line says that it is about what the tool accepts on its own. "With a new model, keep a person checking." is out (Will: its point was not clear)._

_Changed 17 Dec, ~17:30 (Will's review of the draft; Will with Claude). "On any microscope" is out of part 1: we built it for three kinds of data, not for every microscope. Part 4 says which masks ("the masks we're evaluating"), what the held-back images are (37 lamella images, not used to build the judge, scored once when it was final) and what is counted (the best of the four masks ranked first; that is the mask a person corrected). The dial line names the trade: cautious 19 accepted, 0 bad; lenient 28 accepted, 2 bad, where "bad" is an accepted mask with more than 0.4% of its pixels wrong (`docs/notes/2026-12-17-lamella-holdout-locked.md`; balanced, 26 and 1, is not said). The retraining lines are out (Will: the numbers add little): "Fix the ten images it rates worst, retrain, and error drops from 5.5% to 3.1." and "Ten random ones: 3.8." Their scene is still in `scenes.html` as `s4c`, to bring back by adding its row to `timeline.json`._

### 5. Why it matters (Fred, Yoel, Giorgia)

*On screen: the whole loop once more. Then the four faces, the name, the link and a QR code.*

**YOEL:** Any lab can run it.

**YOEL:** It's open source, and your images never leave your computer.

**GIORGIA:** So if you need to evaluate your segmentations, give it a go!

**If it runs long,** cut first: Fred's line in part 5, then "You choose how careful it is" (the dial shows it).

**Cut to reach two minutes (17 Dec),** and still shown on screen: brain tissue and placenta, our own neural network, the numbers for each level of care. Gone: the maths olympian.

## What it has to do

**Agreed on the call:** faces first, all four joining a call, in about 10 seconds. Problem in at most 20. Then method, results, conclusion. Everybody speaks, about 30 seconds each, faces in the corner.
Method and results matter more than the product demo: about 10 seconds of its best parts and a link. Show the loop from the lab to review and back. Hit every point of the brief, with 5 to 10 seconds on the priority strategy.
Made by people, a bit artistic, with a soundscape and no AI look. Lean on being young and mostly not microscopists.

**Added by Yoel and Fred (17 Dec):** the bigger picture (training models, where else it fits, any lab can run it itself), and a short moment that shows the work behind it. Without that, a viewer may think we fitted our rules to a small set.

**Check against what is marked.** The rubric is not published; this uses the brief's four expected outputs and what the organisers said they value.

| Asked for | Where |
|---|---|
| Quality without ground truth | Part 2, and 68% in part 4 |
| Ranking of all predictions | Part 2, and the 3D order on screen in part 4 |
| Metrics or maps of wrong regions | Part 2, the error map |
| Strategy for expert review | Part 3, worst first, A or B; part 4, how careful, and what to correct first |
| Domain understanding, physical meaning | Part 2, one solid piece. The weakest part: give it a clear picture |
| Robustness | Part 2, what we tried and dropped; part 4, held-back images and a stated limit |
| A closed loop | Part 3, the retraining in part 4, and again in part 5 |
| Understood by reviewers outside the field | Part 1: show what a mask is, in pictures |

**Get these right**

- **Correction (Will with Claude, 17 Dec, 15:10): judge v7 has no "three questions".** It does not score fit, physics and agreement and add them up. It has one rule per object (`shared/app/mask_inbox/judge/v7/`): for lamella with 3 or more masks, the mask that fits the image best where the masks differ comes first, a lamella in pieces goes behind, and the rest follow by agreement; vesicles use a vote of the other masks; placenta uses a vote in which masks that fit the image count for more; any other object uses agreement, and a person decides. "We kept three questions" (Fred's part 2) should say what was kept as these rules. Reworded in part 2 (17 Dec, ~15:20); Fred to check it sounds like him. Picture: `2a_judge_v7` (video) and `fig_judge_v7` (write-up), made by `workspaces/will/video/clips.py`.
- **Don't say "42 failed" or "most failed".** In the experiment log, "dropped" (42 of 219) also counts runs that crashed or were stopped, and "kept" (122) counts checks and results, not things that went into the judge. Say "over two hundred experiments" and nothing about how many failed. The techniques picture (`2a_techniques_manim`) no longer shows the 42.
- **How the judge grew, on the given masks (picture `4_judge_progress`):** lamella, corrected mask first on the 132 dev images: 32% (night 1) -> 59% (v5) -> 72% (v6) -> 72% (v7), then 68% on the 37 held-back images. Vesicles, order: 0.72 -> 0.89 -> 0.98 -> 0.98. Placenta: 0.93 -> 0.93 -> 0.94 -> 0.96. Sources: `shared/explorer/web/results/experiments.json` (16 Dec 08:18, 09:12), `docs/notes/2026-12-16-judge-audit-and-v6.md`, `shared/app/mask_inbox/judge/v7/card.json`. The 132 helped choose the lamella rule, so 68% is the number to say.
- **What our numbers mean (picture `4_scores_explained`):** lamella, how often the corrected mask of the 4 is put first (guessing: 1 in 4); 3D, how close our order of the masks is to their true order (0 is luck, 1 is the same order; vesicle volume CryoET020 is 0.95, two pairs of neighbours swapped).
- **Part 2, the search (17 Dec, ~14:40):** the eight families and their counts are `techniques.json`. The bars are dev images, corrected mask first among the 4, per image (`shared/explorer/web/results/experiments.json`): masks vote 29 to 34%; DINOv2 features 15 to 19%; reverse classification accuracy 15 to 26% (per milling sequence); SAM2 46% (E11); the learned mix of 32 signals 64%, then 8 to 15% on an unseen group; our own network (judge100) 80%, but its lead did not hold on masks from our own models (-5.6 points, -13.0 to +1.9) and it needs model files, so it is left out; image fit 61% (sweep); plus one piece 66% (E24). Vesicles: the vote orders the masks at 0.89 on the 5 labelled tomograms, image fit 0.34 or less (vesicle sweep). "Model confidence" needs the models, which we don't have; "microscopy self-checks" need two halves of the raw data. Don't say "every technique was tested": the bars are the ones we ran; the rest of a family was judged from its papers.
- **Part 2, inside the judge (`img_0147`, a dev image from the same milling run as `img_0146`):** judge v7's own code, step by step (`workspaces/will/video/manim_assets.py`). Its three model masks are 0.24%, 1.63% and 1.33% wrong; the judge orders them best, middle, worst. The masks differ on 2.2% of the pixels. The best mask agrees least with the others (98.49% against 98.49% and 98.61%), so a vote would put it last. 35 in 100 of the dev masks that agreed this much were good, just below the lenient line, so all three levels ask a person. 73% of its truly wrong pixels are in the reddest tenth of its map. **Why not `img_0146`, the image of part 1:** there two of the three masks lose on a handful of crack pixels no other mask marks (8 and 4 pixels), and without those the appearance fit alone would put the best mask last. True to the judge, but not a fair picture of image fit. Image fit alone gets the corrected mask first in 61% of dev images, not always.
- **Part 2, volumes:** `CryoET020`, the vote's scores 0.80 to 0.87 against true overlaps 0.80 to 0.88, same order at 0.95 (rank correlation). `WL011`: weights from how well each mask fits the image; two masks are the same file and count once; the judge's first is also truly the best (0.91). Two volumes, so a picture, not a result: the results are in part 4.
- **"Backed by literature":** the ideas are, our exact settings are not. Say "built on published methods, tested by us". What each part rests on: `2026-12-15-targeted-literature.md`, section 7.
- **40, 79 and 200:** 40 techniques with 79 sources (`shared/explorer/web/techniques.json`; mostly abstracts were read, so say "went through", not "read 79 papers"). 219 entries in the experiment log on 17 Dec, 42 of them dropped (`shared/explorer/web/results/experiments.json`).
- **The 37 images:** 25 of 37, with a wide range (43 to 85% per milling sequence). Even the low end beats luck. "Bad" is more than 0.4% wrong pixels. `2026-12-17-lamella-holdout-locked.md`. Don't say "never seen", and don't say they prove that our later versions got better: read the caveats there. 3D numbers: `shared/app/mask_inbox/judge/v7/card.json`.
- **5.5 to 3.1%, against 3.8% (changed 17 Dec, 12:20):** now from the larger run, 25 repeats, where the gain over random is 0.7 points (0.4 to 1.0) and shows at 5, 10, 15 and 20 images, not at 3. The 3.4 and 4.3 said before came from a run of 15 repeats that failed one of its own checks, so don't use them. The ten are bad ones from different scenes, not simply the ten worst. Our experiment, outside the app, with the one-mask checks that judge v7 took over from v6. On vesicles and mitochondria it is not proven. `shared/night2/out_closed_loop_lamella_curve.md`.
- **"Any lab can run it today":** yes for installing it (one command, or a container built from the code). No for trusting its Accept on their own models without checking. The code must be public first; the ready-made container is not published.
- **Industry:** nothing was tested there, so name it as where it could go. On an object it doesn't know, it ranks and marks places, and a person decides about every image.
- **Agreement:** the organisers said on 16 to 17 Dec that rebuilding the truth by combining the masks is against the purpose of the challenge (`2026-12-15-challenge-1.8-brief-and-data.md`, "Organiser Q&A"). Our 3D order does compare each mask with the others. So say that it picks the best mask and compares them as evidence, never that it merges or votes for a true mask.
- **Physical rule:** use "the lamella is one piece". Not "vesicles are round": judge v7 has no such check.
- **Tests on other data** (synapses, mitochondria, nuclei): those scores are from judges before v7, so leave them out or run v7 first.
- **How careful (the dial in part 4):** the three modes on the 37 held-back images: 19, 26 and 28 accepted, with 0, 1 and 2 bad. `2026-12-17-lamella-holdout-locked.md`.
- **"About 99% of their pixels":** the model masks match the corrected one on 99.7% of pixels in the middle case, and differ from each other by about the same (`2026-12-15-lamella-signal-sweep.md`). Lamella only.
- **Our own neural network:** on the given masks it led 83% to 60%; on masks from our eight other models it was 5.6 points behind judge v6, but the range includes no difference (-13.0 to +1.9). So "its lead disappeared", not "it failed" or "it overfit". It is left out of the tool; whether we hand it in separately is still open in `AGENTS.md`.
- **A or B, and drawing, in part 3:** real, on `img_0130`. The tool had put the worst of the three masks first (1.5% of its pixels wrong) and marked the wrong part red. One outline around the mistake, named "Background", brings up a mask with 0.2% wrong. The film says "The better mask comes out on top". So don't say here that the tool picked the right mask by itself. Checked again on the app of 17 Dec, 14:28 (`a32e5f42`) with a line around the whole mistake: the same result. A volume cannot be corrected, only ranked.
- **"Plug it into your autonomous lab":** true for our side. The app takes images from other software and sends decisions back (`shared/app/mask_inbox/docs/sending-images.md`, `receiving-decisions.md`). We have not connected a real microscope or model, so don't say that the loop runs. **Don't use the A or B part of the long film `loop-v3.mp4`:** four of the first five answers on `img_0022` are wrong by the key, and it ends on a worse mask (4,250 wrong pixels) than the tool had put first (916).
- **Fewer clicks than redrawing:** nobody has timed it and nobody outside the team has used it. "Feels like a big step" is fine. "Saves hours" or "ten times faster" is not.

**Still open**

- **The name.** The tool is called Grounded for now (Yoel, 17 Dec, a placeholder). Is it final? Needed before anybody records.
- **The link.** A short demo only works if people can try it, and the browser demo is not online yet. Waits for Yoel's yes.
- **Who speaks where.** Giorgia leads the introduction (Yoel, 17 Dec). The rest is a proposal. Will can swap with whoever wants the results.
  **Will (17 Dec) would like to speak about the techniques we tested, our runs and what we found.** That is Fred's part 2 now, so Will and Fred settle it. (17 Dec, ~14:40: part 2 now carries what was tried and dropped, so Will's draft below is folded into it; if Will speaks it, he takes the first block of part 2.) One way: Fred keeps the three questions, and Will opens the results with what was tried and dropped. The script above is not changed for this yet.
  Draft lines for Will, about 20 seconds, to open part 2 before Fred's three questions (not yet agreed with Fred):
  > **WILL:** We went through forty published techniques and ran over two hundred experiments. What failed taught us the most. On the lamellae, letting the masks vote barely beats guessing. Big pretrained vision models, even Segment Anything, did worse than simple checks. And a learned mix of thirty-two signals looked great, until we tried it on a milling run it hadn't seen: it fell to under 15%.

  Sources: voting, the first entry of 15 Dec in `shared/explorer/web/results/experiments.json`; Segment Anything (SAM2) alone puts the corrected mask first in 46% of dev images against 57% for the plain image fit (E11), DINOv2 features 15 to 19%; the learned mix, 64% overall but 8 to 15% on one unseen group. Fred would then start at "So we kept three questions". Picture under it: `workspaces/will/video/experiments_timeline.py`, every logged experiment as a dot over three days (122 kept, 42 dropped).
- **3D pictures in the results (Will, 17 Dec).** Will wants renders of the volumes in part 4. First drafts exist: a turntable of the labelled vesicles of `CryoET020` over a slice of the tomogram, and judge v7's first and last mask side by side with the wrong parts in red and blue, for vesicles and placenta (`WL011`). They could take the place of the small "3D order" text. Made by `workspaces/will/video/render3d.py`; the pictures are on Will's workstation (`data/_work/video/`) and leave it only with his yes.
- **The captions in part 1.** Degree and subject of all four, in the same pattern and short enough for one line.
- **Recording together.** One of us has to leave at about 16:30 today, so film the opening call before that.
- Will can ask about filming at a microscope. It would suit 0:10 or the end.
