# Can the review strategy be made much better? What was tried, and the one thing that helped

_2026-12-16, 15:00, Yoel with Claude. Source: `clean.py`, `queue2.py`, `ab.py`, `ab_score.py` here; plans fixed beforehand in `PLAN-2.md` and `PLAN-3.md` (additions are marked there). Lamella, 132 dev images, 3 model masks,
the judge the app ships since 14:33. Status: done. One change is proposed, Yoel decides._

**No cleverer order beat "sure places first, then stop". What limits the result is how often the expert is right, and showing two outlines, A and B, got more right answers than asking for the material.**

## 1. The decided strategy holds on the new judge, and on many more masks

Result = bad masks made fine minus fine ones spoiled. Each expert error rate is an average over many random runs.

| Expert wrong on | Today's Review: before (biggest first, 178 questions; result after 150) | Today's Review: decided (52 questions) | All 396 model masks: before (1,482 questions) | All 396: decided (482 questions) |
|---|---|---|---|---|
| 0% | 3 | **7** of 14 | 39 of 99 | 35 of 99 |
| 10% | -2 | **5** | 25 | **31** |
| 20 to 25% | -8 (25%) | **3 to 4** (25%) | 11 (20%) | **27** (20%) |
| 30% | not run | 3 | -2 | **23** |

Today's Review is 40 images from 17 milling sequences. The 396 masks come from 41 sequences, and there the lead with an expert who makes mistakes is clear (10%: 7 masks, 1 to 13; 20%: 16, 7 to 27; 30%: 25, 11 to 41).
With a perfect expert, asking everything gains 4 more masks (1 to 8) for three times the questions.

**A person is needed now.** With judge version 5, copying the other masks' answer without asking did almost as well as our simulated experts (`EVAL.md`). On today's judge it does not: 6 of 14 made fine but 5 good ones spoiled, and
more wrong pixels than before. A perfect person on the same places: 7 made fine, none spoiled.

## 2. Tried to beat it: no

| Idea | What came out |
|---|---|
| **Clean questions:** split places so that each has one dispute | More is fixable in the end, but more questions: 8 masks after all 136 questions, against 7 after 52 |
| **Ask where it pays:** predicted chance of a mistake times size | The prediction works (0.81; counting votes alone 0.77), but no gain: about level with a perfect expert, worse once the expert makes mistakes |
| **Reuse answers** in a series of near-identical images | The same place has the same true answer in 89% of pairs, but reuse also copies the expert's mistakes: from 5 masks down to 0 to 4 at 10% errors. Dropped |
| **Ask only where the mask is likelier wrong than the expert** | On the 396 masks a careful expert gets much further (perfect: 76 against 35; 10% errors: +19, 7 to 33), for 4 times the questions. From 20% errors no gain |
| **One question per dispute,** finished image by image | At the end +10 masks (3 to 19) for a perfect expert on the 396, no gain from 20% errors. On today's Review no gain, and behind halfway |

So the order is near what this information allows. Looking further on 14 bad masks would only find luck.
For a careful expert, "ask where the mask is likelier wrong" is a good order for the places behind the button. Not built.

**How far could it go?** A perfect person who answers every clean question of 60 pixels or more makes 10 of the 14 bad masks fine, because the rest are thin slivers and mistakes that all three models share.
So there is no 100 times better to be had from asking better-chosen questions.

## 3. What does matter: the question itself

From a perfect expert to one who is wrong on 30%, the result falls from 7 masks to 3. So we tested the question. Same 120 sure places (half real mistakes, half false alarms, 35 sequences), four fresh Claude agents, pictures only:

| Question | Right (luck 50%) | Real mistakes caught | False alarms recognised |
|---|---|---|---|
| Today: "Which material is this?" | 63% (49 to 75%) | 60% | 67% |
| New: "Which outline fits better, A or B?" | **72%** (62 to 82%) | 75% | 70% |

- **The difference is +9 points (+3 to +18),** a win by the rule fixed beforehand.
- **Their confidence also means more:** when sure of an outline they were right in 86% of 37 places, when guessing in 54% of 24. With the material question they were sure only 9 times.
- It stays blind: the drawing does not say which one is the mask under review.
- It only works where the other masks agree on one answer. Other places keep today's question.

**Limits.** Two agents per question, so part of the gain could be those agents. They are not specialists, and these are hard places, many only a few pixels wide. What it means for repaired masks was not measured:
by the table in section 1, about 10 points fewer mistakes is worth about one more mask of the 14.

## Proposed

Show A and B next to each other for the sure places, as the quick first answer. **Yoel (16 Dec): only if the expert keeps every finer option.** So on the same screen: "Neither, name the material" (today's question), "Draw it myself"
(the drawing that exists already) and "Not sure". Nothing is taken away. Before that, one of us answers about 20 places each way: that says more than more agents would.
This changes the decision of 16 Dec ("the app does not say what any mask shows there"), so it needs Yoel's yes.

## Corrections made on the way

- A first look said that all bad masks could be made fine. That was choosing the right mask pixel by pixel, which no person can do.
- "Ask where it pays" first looked twice as good early in the queue. That version jumped between images; finished image by image, the lead was gone.

Run: `gains.py --app`, `cache.py`, `clean.py`, then `queue2.py` (needs `picks.json`: the judge's pick and verdict for each image). `ab.py <folder>` draws the questions, `ab_score.py` scores them.
