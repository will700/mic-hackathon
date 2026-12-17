# The script of our video

_2026-12-17, Yoel with Claude. Source: the team call of 17 Dec, steers from Yoel and Fred the same day, and how each of us explains things on our calls of 15 to 17 Dec. Status: rough first draft to read aloud and change. About 400 words, roughly 2:30 at a normal pace (the form allows 2 to 3 minutes)._

Change any line that doesn't sound like you; keep the numbers and the limits as they are.

**What changed since the skeleton:** Fred's two parts are one, the search first and then the three questions that survived it. The results show a choice of how careful to be, and not one score (Fred). The end says that people stay in, and that the step from redrawing to clicking is the point (Fred).

**Who films and makes what, and what is still to settle:** the shared plan, https://claude.ai/artifact/Vn3oPz5tDU6FDy42ZGgKUD (opens once Yoel has shared it). The words stay here.

## Script

### 1. Us, then the problem (Giorgia)

*On screen: four windows join a call, two by two. Under each face a caption fades in as that person says their name: name in bold, then degree and university. All four stay up until "three days building [NAME]", about five seconds, so they can be read.*

| Caption | Second line (Yoel's idea, 17 Dec). `[?]` each of us: correct your own |
|---|---|
| **Giorgia Riley** | PhD [subject], Oxford |
| **Fred Levy** | [degree] Physics, Manchester |
| **Will Talbott** | PhD [subject], Manchester |
| **Yoel Gal** | BSc Computer Science, Manchester |

*Added in editing (HyperFrames), not while recording. When you film, sit so that the bottom fifth of your window is empty, and turn off the names that the call itself shows.*

**GIORGIA:** Hi, I'm Giorgia.

**FRED:** Fred.

**WILL:** Will.

**YOEL:** Yoel.

**GIORGIA:** We met surfing, and we've spent three days building [NAME].

*Cut to one lamella image. Its four masks flick over it. Brain tissue and placenta appear beside it at the end.*

**GIORGIA:** So, if a model is segmenting your images, it's because you've got way too many to do by hand. Which means no one's drawn the right answer either. So how do you know if it got it right? Here are four masks of the same image. One was corrected by a person. It's really hard to tell which, right? And we had to do it for brain tissue and placenta too, in 3D.

### 2. How it judges (Fred)

*On screen: a wall of 40 techniques. Most go grey. Three stay lit and slide onto the same lamella image, each with its paper in small type.*

**FRED:** We didn't want to just invent a metric, because no one would take it seriously. So we went through forty published techniques and ran over two hundred experiments. Even our own neural network got left out, because its lead disappeared on masks from new models. What's left is basically three questions. Does the mask fit the image? Is it physically possible? Like, this slab should be one solid piece. And do the other masks back it up?

*The error map appears.*

**FRED:** Then it ranks them, and shows you where the mistakes probably are.

### 3. The loop (Yoel)

*On screen: the loop film, then about 10 seconds in the app. Small text: "microscope and segmentation replayed".*

**YOEL:** So this is the actual tool. Images come in from the microscope. If it's sure, they go straight through. If they're bad, they get sent back. Everything in between comes to you, worst first. It takes you to the exact spot and asks, which one's better, A or B? You click one, the mask gets fixed, and it goes back to the lab.

### 4. Results (Will)

*On screen: two masks on top of each other, zooming in until the few different pixels show. Then 68 against 25.*

**WILL:** These masks already agree on about 99% of their pixels. So it's like marking a maths olympian's homework and finding the one line that's wrong. On images we held back, it picks the corrected mask 68% of the time. Guessing gets you 25.

*A dial: cautious, 19 of 37 accepted, 0 bad. Balanced, 26, 1 bad. Lenient, 28, 2 bad. Then small: "3D order 0.98 and 0.96, on 5 and 2 labelled volumes".*

**WILL:** And you choose how careful it is. On cautious, it accepted half of them, and none were bad. With a model it's never seen, it's less reliable, so keep a person checking.

*Two falling lines: 5.5 to 3.4, and 5.5 to 4.3.*

**WILL:** It also helps you train better models. Fix the ten images it thinks are worst, retrain, and the error drops from 5.5% to 3.4. Ten random ones only get you to 4.3.

### 5. Why it matters (Fred, Yoel, Giorgia)

*On screen: the whole loop once more. Then the four faces, the name, the link and a QR code.*

**FRED:** We're not trying to take the person out. But going from redrawing masks to clicking a few buttons already feels like a really big step.

**YOEL:** And any lab can run it themselves. It's open source, and your images never leave your computer.

**GIORGIA:** So if you've got more images than people to check them, try it.

**If it runs long,** cut first: "And we had to do it for brain tissue and placenta too, in 3D" (the picture says it), then the maths olympian line.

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

- **"Backed by literature":** the ideas are, our exact settings are not. Say "built on published methods, tested by us". What each part rests on: `2026-12-15-targeted-literature.md`, section 7.
- **40, 79 and 200:** 40 techniques with 79 sources (`shared/explorer/web/techniques.json`; mostly abstracts were read, so say "went through", not "read 79 papers"). 219 entries in the experiment log on 17 Dec, 42 of them dropped (`shared/explorer/web/results/experiments.json`).
- **The 37 images:** 25 of 37, with a wide range (43 to 85% per milling sequence). Even the low end beats luck. "Bad" is more than 0.4% wrong pixels. `2026-12-17-lamella-holdout-locked.md`. Don't say "never seen", and don't say they prove that our later versions got better: read the caveats there. 3D numbers: `shared/app/mask_inbox/judge/v7/card.json`.
- **5.5 to 3.4%:** our experiment, outside the app, with the one-mask checks that judge v7 took over from v6. The gain over random is 0.9 points (0.5 to 1.6). With 3 or 5 images it is not clear, one of the run's own checks failed, and on vesicles and mitochondria it is not proven. `shared/night2/out_closed_loop_lamella.md`.
- **"Any lab can run it today":** yes for installing it (one command, or a container built from the code). No for trusting its Accept on their own models without checking. The code must be public first; the ready-made container is not published.
- **Industry:** nothing was tested there, so name it as where it could go. On an object it doesn't know, it ranks and marks places, and a person decides about every image.
- **Agreement:** the organisers said on 16 to 17 Dec that rebuilding the truth by combining the masks is against the purpose of the challenge (`2026-12-15-challenge-1.8-brief-and-data.md`, "Organiser Q&A"). Our 3D order does compare each mask with the others. So say that it picks the best mask and compares them as evidence, never that it merges or votes for a true mask.
- **Physical rule:** use "the lamella is one piece". Not "vesicles are round": judge v7 has no such check.
- **Tests on other data** (synapses, mitochondria, nuclei): those scores are from judges before v7, so leave them out or run v7 first.
- **How careful (the dial in part 4):** the three modes on the 37 held-back images: 19, 26 and 28 accepted, with 0, 1 and 2 bad. `2026-12-17-lamella-holdout-locked.md`.
- **"About 99% of their pixels":** the model masks match the corrected one on 99.7% of pixels in the middle case, and differ from each other by about the same (`2026-12-15-lamella-signal-sweep.md`). Lamella only.
- **Our own neural network:** on the given masks it led 83% to 60%; on masks from our eight other models it was 5.6 points behind judge v6, but the range includes no difference (-13.0 to +1.9). So "its lead disappeared", not "it failed" or "it overfit". It is left out of the tool; whether we hand it in separately is still open in `AGENTS.md`.
- **"You click one, the mask gets fixed":** true in the app for flat images, when the answer shows that the mask is wrong there. Volumes cannot be corrected, only ranked. In the short loop film the one answer corrects nothing, so put the clip `clip-fix.mp4` under this line (being recorded on 17 Dec, on Yoel's laptop).
- **Fewer clicks than redrawing:** nobody has timed it and nobody outside the team has used it. "Feels like a big step" is fine. "Saves hours" or "ten times faster" is not.

**Still open**

- **The name.** Front runners on the call: JudgeMent and Truthpaste (one for, one against). Needed before anybody records.
- **The link.** A short demo only works if people can try it, and the browser demo is not online yet. Waits for Yoel's yes.
- **Who speaks where.** Giorgia leads the introduction (Yoel, 17 Dec). The rest is a proposal. Will can swap with whoever wants the results.
- **The captions in part 1.** Degree and subject of all four, in the same pattern and short enough for one line.
- **Recording together.** One of us has to leave at about 16:30 today, so film the opening call before that.
- Will can ask about filming at a microscope. It would suit 0:10 or the end.
