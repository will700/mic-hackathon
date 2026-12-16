# Plan, round 2: more out of every question (written before the queue test was run)

_2026-12-16, Yoel with Claude. Source: Yoel asked to make the chosen strategy much better. Status: fixed before the run; results go in `EVAL-2.md`. What was looked at before this plan: how many wrong pixels each kind of
question could fix, how well a place can be predicted, and that the same place in two images of one series has the same true answer in 85 to 93% of pairs._

**Three changes, added one at a time to "sure places first, then stop" (the decided strategy):**
1. **Clean questions.** One place is one connected patch with one dispute (the mask says X, another answer says Y), at least 240 pixels. "Y" takes over exactly those pixels, not a whole mixed area.
2. **Ask where it pays.** Score = chance that the mask is wrong there times size. The chance comes from a small formula (how many masks disagree, size, thickness, looks like its X or Y neighbours, the judge's score of the mask),
   learned on the other milling sequences only. No material names, no image names.
3. **Reuse answers.** In a series of near-identical images (found without labels, by comparing thumbnails), an answer counts for the same dispute at the same spot (boxes overlap by 30% or more) in the other images. How much it
   counts is learned on the other sequences. A place that becomes at least 85% certain is corrected without asking; one under 10% is not asked any more.

**Test.** The whole list is one queue. After every answer: bad masks made fine minus fine ones spoiled, and wrong pixels fixed. Two queues: (a) the 40 images the app's judge sends to Review today; (b) for more power, every dev image
with each of the 3 models as the mask under review (3 queues of 132).

**What counts.** Questions needed to reach what the decided strategy reaches when it stops, and the result after the same number of questions. The gain is real only if the 95% interval, redrawing whole sequences, excludes no gain on (b).

**Experts.** Perfect, and wrong on 10% and 25% of places. Mistakes are tried both ways: new for every place, and repeated on every look-alike. Reuse could multiply a mistake, so this is the test that could kill it.

**Not claimed.** The same 132 images were used to think of these changes. The holdout stays shut; a fresh check needs the team's yes.

## Added after the first run on queue (a), before any run on queue (b)

On (a) none of the three changes beat the decided strategy once the expert makes mistakes, and reuse multiplied the mistakes. Two ideas follow from why it failed. They are judged on (b) only.

4. **Ask only where the mask is more likely to be wrong than the expert.** Changing a place on the expert's word gains size times (chance the mask is wrong minus chance the expert is wrong). So that is the score, and the tool stops
   when it reaches 0. The expert's error rate is set to 20% beforehand, close to what the simulated experts showed.
5. **One question per dispute.** All patches of an image with the same dispute (the mask says X, the same other masks say Y) are shown and answered together.

## Added after the runs on (a) and (b)

The chance formula at its best cut picks the same questions as a plain rule, so the plain rule is the last candidate: **6. "One question per dispute": ask where all other masks agree on one other answer, all patches of that dispute in the
image together, the largest total first. Images with the largest disputed area first, and each image is finished before the next** (the runs before jumped between images, which a person would not do). Same size limit, nothing trained.
It is compared with the decided strategy at the same number of questions and at the end, on (a) and (b), then with simulated experts on the pictures of (a).
