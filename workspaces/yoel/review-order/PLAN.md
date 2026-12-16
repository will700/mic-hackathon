# Plan: which order finds and fixes the most mistakes for an expert's time? (written before any result)

_2026-12-16, Yoel with Claude. Source: Yoel asked for an eval of the recommended order, with a simulated expert. Status: fixed before the run. Results go in `EVAL.md`; anything changed after seeing results is said there._

**The order on trial ("sure, then big").** Places where most other masks disagree come first (over 75% on average on lamella, over 70% in 3D), biggest first among them, then the other places, biggest first.

**What it must beat:** the app today (biggest first). Also shown: surest first, sureness times size, random, and the best possible order (needs the true label).

**Data.** Lamella, the 132 dev images with the 3 model masks, as the app sees them. The main set is the 49 images that judge version 5 sends to Review (230 places, 19 milling sequences). 3D: the 7 labelled volumes,
a spot check only. The holdout stays shut.

**One answer, as in the app.** The expert says which material is in the place. The app then fills the place with it. The gain is wrong pixels before minus after, so a wrong answer, or a place with two materials, can make a mask worse.

**What "better" means** (Claude's suggestion; Yoel can change it):
1. Main: wrong pixels fixed after the first 1, 2 and 3 places, as a share of what all places of that image could fix. Each image counts the same, then each sequence.
2. Beside it: real mistakes found in the first 1, 2 and 3 places.
3. For the list of images: share of bad masks made fine, and of wrong pixels fixed, after 10, 20 and 50% of all answers. Bad means below the pixel accuracy Will's judge uses (0.99561); 26 of the 49 are.

**The verdict.** "Sure, then big" wins only if the 95% interval of its difference to the app today, redrawing whole sequences, is above 0 on measure 1 after 1 place. If the interval holds 0: no proven difference, and we say so.

**Experts.**
- Perfect: always names the true main material of the place.
- Simulated by Claude agents that see only the picture and the question the app asks. They never see the label, how sure the judge is, or any score. Three kinds, each answering all 230 places in shuffled order:
  neutral (as the app asks, not told which answer is the mask's), defender (told the mask's answer, looks for reasons that it is right), attacker (told the mask's answer, looks for reasons that it is wrong).
  Defender and attacker are the two ways a real person can be biased. An order is only good if it holds for all three.
- They are not specialists, so their error rate is not a person's. What counts is whether the winner changes when the expert makes mistakes.

**Known weakness.** The 75% line was noticed on these same images (it is the middle of the two levels that three masks allow). So other lines, 60 to 90%, are shown too. A last agent gets all of this and tries to break the conclusion.

_Correction, 16 Dec, after the run: the experts could partly tell how sure the judge is, from how many materials a question offered. See "The check" in `EVAL.md`._
