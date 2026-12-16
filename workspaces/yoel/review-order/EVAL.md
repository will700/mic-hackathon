# Which places should an expert check first? The eval and what it says

_2026-12-16, Yoel with Claude. Source: `gains.py`, `sheets.py`, `eval.py` here, plan fixed beforehand in `PLAN.md`, 690 answers of simulated experts in `answers.csv`, then an independent agent that tried to break it. Status: done.
Yoel chose the suggested strategy on 16 Dec (`docs/decisions.md`); it is being built in `shared/app/`. As a picture: `strategy.html` (made by `strategy_picture.py`)._

_Update, 16 Dec 15:00: the judge changed at 14:17 and 14:33. On it this strategy still holds, and the "Nobody" row below no longer does: a person is needed. Newer numbers: `EVAL-2.md`._

**Put the places where the other masks clearly disagree first, and stop after them.** Sure places first looks better than biggest first, but that is promising, not proven. The clearer result: places after that gain little with a
perfect expert, and do harm with one who makes mistakes.

**Data.** The 49 lamella dev images that judge version 5 sends to Review, best of the 3 model masks, 230 places. 26 of the 49 masks are bad (below the pixel accuracy Will's judge uses, 0.99561). *Sure*: on average over 75% of the
other masks disagree there (62 places). An answer fills the whole place with the material named, as the app does, so a wrong answer spoils correct pixels.

**Experts.** Perfect: always names the true main material. Neutral, defender (looks for reasons the mask is right) and attacker (looks for reasons it is wrong): Claude agents that answered all 230 places from the pictures alone.
They named the right material in 70%, 79% and 70%. They are not specialists.

## 1. Which place first? Sure, then big: promising, not proven

| After the first place, perfect expert | Biggest first (app today) | Sure, then big | Best possible |
|---|---|---|---|
| Share of what can be fixed | 37% | **56%** | 83% |
| Share of the real mistakes found | 22% | **40%** | 52% |

- The difference is +19 points (+2 to +37), which passes the rule in the plan. But only 14 milling sequences have anything to fix: 6 better, 7 the same, 1 worse. A stricter test (sign flip) gives p = 0.08, and without the best
  three sequences +2 is left. For real mistakes found: +18, p = 0.03. All 132 images: +11 (+3 to +20).
- After two or three places there is no proven difference in pixels fixed. All three simulated experts point the same way.
- "Sureness times size" is hardly better than size alone (+5, 0 to +15).
- **3D (5 and 2 labelled volumes, perfect expert): no difference.** The biggest places there are sure anyway. Six places fix 38 to 44% of what can be fixed, so a person needs a way to see more than 6.

## 2. When to stop? After the sure places

| Expert | Asked | Wrong pixels fixed | Bad masks made fine (of 26) | Fine masks spoiled (of 23) |
|---|---|---|---|---|
| Perfect | 62 sure places | 33% | 13 | 0 |
| Perfect | all 230 | 40% | 13 | 0 |
| Neutral | 62 sure places | 24% | 11 | 1 |
| Neutral | all 230 | **-6%** | 10 | 5 |
| Defender | 62 / 230 | 27% / 17% | 11 / 10 | 1 / 3 |
| Attacker | 62 / 230 | 28% / **-7%** | 12 / 10 | 1 / 6 |
| **Nobody:** sure places filled with what the other masks say | 0 | 23% | 12 | 2 |

- **The harm comes from a few big unsure places** in odd images (torn slabs, bright flaps), mostly "lamella" said where the label has background. Asking them pays off only for an expert who is wrong on fewer than about 5% of them.
- **The last row keeps us honest.** With no person at all, the sure places give almost the same result as with our simulated experts. A person adds clear value there only if they are better than these agents. So never write that
  "asking an expert about the sure places repairs as many masks for a quarter of the work" without that row beside it.

## 3. Which image first? Most sure area first: small gain, not proven

Sorting Review by the area of the *sure* places instead of all marked places makes 13 masks fine against 4 after half of the answers (perfect expert). But most of that gain is the same effect as in section 2. If only
sure places are asked, it is 9 against 6 (difference 0 to +7). It costs nothing and was never behind today's list, so it is a sensible default, not a claim. 18 of the 49 images have no sure place; 2 of those hold a real mistake in a marked place and 4 are bad masks.

## Suggested for the app

1. Sure places first, biggest first among them.
2. Then say "that was the important part". The other places stay behind a button.
3. Sort Review by the area of the sure places.
4. 3D: a "show more places" button.

**A simpler rule for lamella (a lead, found on the same images):** call a place sure when the other masks agree on one answer there. The app already knows this (`others` in `places()`), and no 75% line is needed. 59 places, the
same 13 of 26 masks, and 56% after the first place as well. It does not work on 3D, where there are only two answers.

## The check, and what it corrected

A fresh agent recomputed everything and tried to break it; the main numbers were then reproduced in `eval.py`.

- It found the 14 sequences, the weaker p value, the "nobody" row and the weakness of section 3. All are in the text above.
- The filling rule matches the app's `correct.py` for all 219 places the app would show (the app stops at 6 per image; "all" here is 230).
- **The plan said the experts never see how sure the judge is. That was not quite true:** 87% of the sure questions offered two materials, 97% of the others only the mask's own plus "something else". The app does the same.
- None of the agents ever answered "not sure", though it was offered. A person who does would do less harm.
- **The label may lean towards one model.** In sequence c24, 89 to 92% of the label's edges match `model_3` exactly. Without images like that the +19 becomes +16 (its number, not rerun by us).
- The 75% line was noticed on these images. Lines from 65 to 90% give +18 to +25 after the first place.
- Shares such as -368% in the raw output come from dividing by a tiny number. Do not quote them.
- Sections 2 and 3's intervals were added after the first results. The plan only fixed section 1.

Run: `uv run workspaces/yoel/review-order/gains.py` (2 minutes), then `uv run --with tabulate workspaces/yoel/review-order/eval.py`.
