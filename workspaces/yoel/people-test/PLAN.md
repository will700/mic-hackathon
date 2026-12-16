# Plan: can real people do what our numbers assume?

_2026-12-16, for Yoel, by his Claude (agent A). Written before anybody took the test. Every "expert" in our numbers so far is simulated. Changes after the first result go below, with the time._

**Who:** Will, Fred, Giorgia and Yoel. None of them is a specialist in cryo-FIB images, and the result says so.

## What is asked

Both parts use the screens of the app itself, on the 132 lamella `dev` images, never the holdout. Everybody gets the same questions, each in an order of their own. Nothing on the page or in the files it loads says what is right.

**Part 1: A or B.** 20 places, after 2 for practice. Each shows one place of an image twice: as the mask under review has it, and as the two other masks have it.
- The places are drawn at random from all those the app would ask about as A or B in the mask it puts first: 10 where that mask is wrong and 10 where it is right. One place for each image, from as many milling series as there are (the 22 come from 14). No image is in both parts.
- Half and half is the mix of our simulated test (`review-order/EVAL-2.md`), so the two can be compared. Among the images that wait for a person in the app, about 1 in 4 such places is a real mistake. The right answer is as often A as B.
- Left out: places where the corrected mask has no clear answer (one material on less than 80% of the place).

**Part 2: one look for a whole series.** 10 series, after 1 for practice. Each shows an accepted image and 3 to 5 others of the same scene, all ticked. The person unticks what looks wrong.
- **The masks in a series come from all three given models.** With one model a series is nearly always all good or all bad, so after a right Accept there is hardly anything to find. Mixing them is the only way to measure the finding. In the app a person would see fewer bad ones than here.
- The masks are real ones, not damaged by us. 14 of them are bad, spread unevenly. Some series have none.

## What counts as right

The human-corrected mask is the truth.
- **A or B is right** if the chosen side has the material that the corrected mask has on most of the place. Naming the right material counts as right. "Not sure" counts as not right, and is also counted apart.
- **A mask is bad** if more than 0.44% of its pixels differ from the corrected mask: the line of all our lamella numbers, also of Test 5 in `adaptive-triage/README.md`. These mistakes can be hard to see. So we also count only the masks with more than 1% wrong.

## How it is analysed

`analyse.py` does all of it, and refuses until all four results are there.
- **For each person:** the share right with an exact 95% interval, and the middle (median) number of seconds. Time while the window was in the background does not count for the seconds.
- **Together:** the mean of the people. The interval comes from drawing people and questions again 10,000 times, both at once (in part 2 whole series), as four people who answer the same 20 questions are not 80 answers.
- **Part 1** also apart for real mistakes and false alarms, and what that gives at the app's own mix of 1 in 4. **Part 2:** the share of bad masks unticked, and of good masks unticked.
- Nobody is left out, unless they stopped halfway. Whoever says they know these images well is counted, and named as such.

## What we will say

| Part 1, together | We say |
|---|---|
| 70% or more, and the interval lies above 50% | "Four people who are not specialists got x% of hard places right. Our simulation had 72%" |
| Less than 70%, and the interval lies above 50% | "Better than luck, and worse than our simulation." The 72% goes wherever it stands as if it were about people |
| The interval includes 50% | "We could not show that people without training do better than luck at these places." A or B is then described as a way to ask, with no claim that it works |

| Part 2, together | We say |
|---|---|
| 70% or more of the bad masks found, at most 10% of the good ones unticked | "What our simulation assumed (70% and 5%) held for four people" |
| 50 to 70% found | The numbers of Test 5 for a person who finds half: 5.5 to 6.6% bad among the accepted, up to 11% |
| Less than 50% found | "Four people without training missed more than half of the bad masks." The claim "half the work, about 5% bad" then goes from the video and the write-up, or stands beside this number |
| More than 10% of the good ones unticked | It costs extra looks and lets nothing bad through. We say by how much |

Whatever comes out, it is four people, not specialists, lamella only. It cannot say what a specialist does.
