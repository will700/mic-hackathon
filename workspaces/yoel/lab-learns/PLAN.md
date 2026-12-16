# Plan: can a person's first checks save later ones? (written before the run)

_2026-12-16, Yoel with Claude. Status: fixed before any result was seen. Results go in `README.md`._

**Questions.** (1) If a lab checks some of its own volumes and only says "good" or "not good", can the tool then accept others by itself? (2) Which ones should it ask about first to learn the most? (3) In a series of near-identical images, does the answer on one
say something about the next?

**Data,** from the score tables in `workspaces/will/overnight/design*` (no images needed). One "lab" is one of our own models with all its masks in one set. SynapseNet (55 volumes, real labels) and mitochondria (21, real labels) count most; our vesicles and placenta
(truth = vote) are second. Labelled vesicle and placenta volumes are left out. A lab with several models: the first mask by agreement in each volume. Lamella: 132 dev images, each model by itself, for question 3.

**Bad** = the worst quarter of all model masks in that set. For vesicles and placenta Will's lines, overlap 0.797 and 0.835.

**Score of a mask,** one mask alone: the general judge's (average of loose pieces and borders on edges). Several masks: middle overlap with the others. Not tested here: the score with a reference model, which is only on Will's workstation.

**Limit after n checks (5, 10, 15).** The lowest limit for which (bad + 0.5) / (checked + 1) is at most 10% among the checked masks above it, so at least 4 good ones. Also the simple rule of E32 (bad / checked at most 10%).

**Order of the checks:** worst score first (about what the app does), at random, and from the middle (next to the point halfway between the good and the bad ones so far).

**Compared with:** no score at all (accept the rest if the checks say that at most 10% is bad) and accepting everything.

**Person:** always right, and wrong on 10% and 20% of the answers. 300 draws for each lab.

**Reported together:** the share of the whole list that nobody has to open, the share of bad ones in it, and in how many labs that is above 10%. **It works if** it accepts at least 20% of the list with at most 10% bad on both sets with real labels, with a person who is wrong on 10%,
and does better than without a score.

# Round 2: images stream in (written before the run, 16 Dec, after Yoel pointed out that there is never a whole list)

**Question.** Images arrive one by one and the person cannot keep up. Each time the person is free, which waiting image should come next?

**Stream.** The same labs as before (one model, one mask, scored by the general judge), volumes redrawn for each of 200 streams, in random order. The person gives 1 answer for every 2 or every 4 arrivals, wrong on 10%. After the last arrival they go on until nothing waits.
After each answer the careful limit is worked out again. What scores above it leaves the queue, also new arrivals, and comes back if the limit rises later.

**Rules for "next".** (a) Arrival: first in, first out, as the app does while a run goes on. (b) Worst score first. (c) Middle: next to the point between good and bad answers so far; with no answers, the middle score of what has arrived.
(d) Middle until there is a limit, then worst first. (e) Middle until there is a limit, then just below the limit, where one good answer can release the most.

**Measured.** How many images wait on average while they arrive; answers needed until nothing waits; bad ones among the accepted; how often an accepted image is taken back; how long a bad mask waits before the person sees it, in arrivals.
**It is better if** fewer images wait than with (a) with the 95% interval off zero, on both sets with real labels, and no more bad ones are accepted. Also one hard case: the good images come first and the bad ones late.
