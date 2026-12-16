# Can a person's first checks save later ones?

_2026-12-16, 16:15, Yoel with Claude. Source: the scripts here, on the score tables in `workspaces/will/overnight/design*`; plan fixed before the first run (`PLAN.md`). Status: done. **Not in the app:** Yoel dropped it after two attacks (`docs/decisions.md`, 16 Dec). Picture of how it asks: `how-it-asks.html`, for a whole set at once. **For images that stream in, section 4 holds.** Will's E32b (`workspaces/will/dayrun/e32/report_e32b.md`) asks question 1 with the
reference model's score, for vesicles and placenta._

**Yes when a lab brings one model: its first answers can set a limit, and one answer says a lot about near-identical images. Not on the list the app sends to a person today, with three models: there an answer hardly helps the next image.**

## 1. A limit from the first checks, with real labels

One of our models at a time, scored by the general judge (one mask, no object settings). The person only says good or not good, and is wrong on 10%. 10 checks, the order "from the middle", the careful limit (at least 4 good answers above it).

| Set | Truth | Accepted unseen | Bad among those (95%) | Accepting without a score, bad |
|---|---|---|---|---|
| SynapseNet, 55 volumes | real labels | 24% | 3% (0 to 8%) | 7% |
| Mitochondria, 21 | real labels | 14% | 7% (0 to 25%) | 25% |
| Vesicles, 42 | vote | 17% | 10% (2 to 20%) | 26% |
| Placenta, 16 | vote | 14% | 0% | 25% |

**The bar set beforehand (20% accepted, at most 10% bad, on both sets with real labels) was met on SynapseNet and not on mitochondria.** With the reference model's score instead, E32b accepts about half of the vesicles, so a better score matters more than more checks.
The looser limit of E32 accepts more (mitochondria 33%, 5% bad), but fails on vesicles with this score (16% bad).

### With the score the app really has (added 16 Dec by the app's agent A, before building it)

The table above uses the score of the general judge. For lamellae, and for volumes without the model file, the app scores one mask by the average of ten checks. The same test with that score, 10 checks, person wrong on 10% (`app_score.py`):

| One model at a time | Accepted unseen | Bad among those | The same with the general judge's score |
|---|---|---|---|
| Lamella `model_1`, 132 dev images, corrected masks as truth | 1% (27% after 15 checks) | 8% (6%) | 15%, 3% bad |
| Lamella `model_2` | 34% | **14%** | 28%, 16% bad |
| Lamella `model_3` | 1% (24% after 15) | 13% (**14%**) | 9%, 9% bad |
| Vesicles, 11 of our models, truth = vote | 16% | **11%** | 18%, 10% bad |
| Placenta, 11 of our models, truth = vote | 11% | 0% | 18%, 0% bad |

**So on real lamella models the limit misses its 10% for two of three models,** by the strict line (0.44% of the pixels wrong). The app's docs must quote these numbers beside the 3% and 7% of the outside sets. The general judge's score would serve this feature better on `model_1` and
`model_3` and no better on `model_2`; the app keeps its own order for now.

## 2. Which to ask about first

Share accepted unseen after 5 checks, same setting:

| Order | SynapseNet | Mitochondria | Vesicles | Placenta |
|---|---|---|---|---|
| Worst first (about what the app does) | 8% | 9% | 1% | 17% |
| At random | 29% | 17% | 15% | 25% |
| From the middle: next to where good turns into bad | 23% | 15% | 16% | 20% |

- **Asking about the worst ones first teaches the tool little at the start:** it learns what bad looks like, and not where good begins. The lead of "from the middle" is clear on vesicles (+16 points, 9 to 23) and within luck on the others.
- **After 15 checks the orders are level,** and on placenta worst first is ahead after 10. So this matters for the first five or so, when a lab brings a new model. It is no reason to change the decided order for a list that has limits already.

## 3. Near-identical images (lamella milling series)

How often a mask is bad, after the answer on another image of its series. Each model by itself, each series counted once, 23 series with more than one image:

| Masks | After a good answer | After a bad answer | Series mixed up (luck) |
|---|---|---|---|
| Our 8 models | 2% (1 to 3%) | 95% (89 to 98%) | 20% / 39% |
| The 3 given models together | 10% (5 to 15%) | 57% (32 to 72%) | 16% / 14% |

**What it would save for a lab with one lamella model,** where the app asks about every image today: ask about one image in each of the 10 biggest series, and let a good answer count for the rest. Given models, person wrong on 10%:
10 answers (8% of the images) settle another 37% (26 to 48%), with 7% bad among them (1 to 17%; with series mixed up 25%). Asking about two images of each series lowers that to 4%, for 25% of the images opened and 27% settled.
**Let only good answers count.** Of the masks that a bad answer would send back unseen, 45% were good.

**On the app's list of today it does not work** (`today.py`; three masks, 40 images from 17 series, 14 bad). After a good answer, 4 to 5 of 17 others were bad (27%, against 35% without asking). The images that a series could settle are already settled by the judge, and the first mask comes from
different models within one series, which is probably why (not tested). This fits `../review-order/EVAL-2.md`, where reusing answers about single places was dropped.

## 4. When images stream in: worst first (this replaces section 2 for a running lab)

Yoel, 16 Dec: there is never a whole list, so there is no middle to start from. It is a priority queue: each time the person is free, which waiting image comes next? Tested on streams (`PLAN.md`, round 2; `stream.py`, `stream_delay.py`): random arrival, 1 answer for every 4 arrivals,
person wrong on 10%. After the last arrival they go on until nothing waits. What scores above the limit leaves the queue by itself.

| Set | How long a bad mask waits: worst first against arrival order | Middle against arrival order | Answers needed: arrival | worst first | middle |
|---|---|---|---|---|---|
| SynapseNet | 0.49 times (0.17 to 0.87) | 1.9 times | 48% | 35% | 57% |
| Mitochondria | 0.43 (0.15 to 0.77) | 1.2 | 66% | 55% | 71% |
| Vesicles | 0.50 (0.26 to 0.90) | 1.3 | 67% | 53% | 67% |
| Placenta | 0.37 (0.13 to 1.00) | 1.8 | 63% | 50% | 73% |

- **Worst first: the person sees a bad mask in half the time.** It also needs fewer answers on average (12 to 14 points), but that is within luck (fewer or as many in 75 to 86% of streams). Bad ones among the accepted: 0 to 3 points more, within luck.
- **No order makes the queue clearly shorter while images arrive.** The limit does that, not the order. By the bar set beforehand (fewer waiting than with arrival order), no rule wins.
- **The middle loses its lead.** With a trickle, the first few images are a random handful, so the person sees good and bad ones anyway. When the bad ones come late it is worst: 74 to 90% answers needed, against 38 to 51% with worst first.
- **One wrong "bad" on a high score can block the limit for a long time.** Asking again about a surprising answer should help. Not tested.

**Who does what.** The judge sees one image and its masks, and nothing else: it returns the order of the masks, a verdict, a map, and `quality` if that means the same for every image. What waits, what the person said, the limit learned from it and the next image are the app's, as only the app knows them.
**A gap in the format:** `rank_score` is only promised to order the masks of ONE image. Comparing images by it works for our judge with one mask (same formula for each image), and not for lamella with three or more (there it is the place within the image), nor surely for a lab's own judge.

## Limits

- "Bad" is the worst quarter of each set, so on mitochondria, where all our masks are poor, a "good" mask can still be poor (line: overlap 0.17).
- The labs are simulated with our own models, and the labs of one set share their volumes. Section 3's savings were worked out after the pattern was seen, on the dev images only.
- The corrected lamella masks may have been made series by series, which could make images of a series look more alike than they are.

Run from the repo root: `uv run workspaces/yoel/lab-learns/learns.py` (all tables), `series.py` (error bars, section 3), `reuse.py` (savings), `stream.py` and `stream_delay.py` (section 4), `today.py` (needs `data/_work/review_order` from `../review-order`).
