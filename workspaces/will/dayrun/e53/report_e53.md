# E53: `judge_v6_fixes` against judge v6, end to end with the weights the app ships

_16 Dec 2026, 21:49 UK, Will's day run (headless Claude). Status: done. Code `validate.py`; function `../reference/judge_v6_fixes.py`; cache `data/_work/dayrun/e53/`._

**Superseded (21:55):** Yoel folded both changes into judge v6 itself at 21:24 (commit 113ece8: content dedup; average of ranks for 3 to 5 distinct vesicle **and** placenta masks), so the app gets them from v6; `judge_v6_fixes` stays only as the tested record. On placenta with 3 to 4 masks the evidence is mixed: here (5 sealed volumes, shipped reference) the reference alone is better at 3 masks, but on 16 volumes (E41 draws, fixed leave-one-out truth, cross-half reference) the average beats the reference alone at 3, 4 and 5 masks (0.63 / 0.74 / 0.71 against 0.58 / 0.64 / 0.61). The larger set supports Yoel's choice.

**Answer: take it for vesicles with 3 to 5 masks and placenta with 5; judging identical masks once is exact.** E41's own draws of given masks on the volumes the shipped @loop references never saw (14 sealed vesicle + 5 labelled; 5 sealed placenta + 2 labelled), judge v6 and the wrapper both run in full:

- **Vesicles, 5 masks: order 0.30 to 0.72 (+0.42, +0.31 to +0.51); real labels 0.44 to 0.72 (+0.28, +0.14 to +0.39); accepted 37% to 54%** (E46: no bad accepts with either order on given masks).
- **Vesicles, 3 to 4 masks: level** (+0.02 and +0.06, intervals across zero; real labels +0.03, -0.04); the first mask is the best slightly less often (73% to 68%, 62% to 56%). Kept in the wrapper because on our own models' masks Fred's rule gains +0.17 at 4 masks (E41); a judge owner who prefers the smallest change can set `SMALL["vesicle"] = (5,)`.
- **Placenta:** at 3 masks v6's own reference (since 19:02) is better than Fred's average (-0.11, -0.12 to -0.09), at 4 level, at 5 the average gains (+0.07, 0.00 to +0.15; real labels +0.16). **So the wrapper uses Fred's rule for placenta only with 5 masks** (changed after this run: the placenta 3 and 4 rows below are of the earlier version; the wrapper now returns v6's result there).
- **Copies:** with all given masks plus one copy saved as 0/255, the order of the originals is unchanged in 18 of 18 cases (8 vesicle + 10 placenta checks).
- `check-judge` passes for vesicle, placenta, lamella and other, with and without weights.

Copy check: 18 of 18 cases give the same order with a 0/255 copy added.

| object | truth | masks | v6 order | fixes order | difference (95% interval) | first is best: v6 / fixes | accepted: v6 / fixes |
|---|---|---|---|---|---|---|---|
| placenta | leave-one-out Dice (5 volumes) | 3 | 0.84 | 0.72 | -0.11 (-0.12 to -0.09) | 80% / 72% | 60% / 68% |
| placenta | leave-one-out Dice (5 volumes) | 4 | 0.89 | 0.84 | -0.04 (-0.14 to +0.08) | 88% / 75% | 78% / 82% |
| placenta | leave-one-out Dice (5 volumes) | 5 | 0.81 | 0.88 | +0.07 (+0.00 to +0.15) | 80% / 78% | 82% / 88% |
| placenta | real label (2 volumes) | 3 | 0.81 | 0.81 | +0.00 (+0.00 to +0.00) | 81% / 94% | 69% / 75% |
| placenta | real label (2 volumes) | 4 | 0.85 | 0.81 | -0.04 (-0.10 to +0.03) | 81% / 75% | 88% / 75% |
| placenta | real label (2 volumes) | 5 | 0.71 | 0.88 | +0.16 (-0.04 to +0.37) | 62% / 94% | 94% / 94% |
| vesicle | leave-one-out Dice (14 volumes) | 3 | 0.63 | 0.65 | +0.02 (-0.06 to +0.09) | 73% / 68% | 49% / 48% |
| vesicle | leave-one-out Dice (14 volumes) | 4 | 0.65 | 0.71 | +0.06 (-0.01 to +0.12) | 62% / 56% | 54% / 52% |
| vesicle | leave-one-out Dice (14 volumes) | 5 | 0.30 | 0.72 | +0.42 (+0.31 to +0.51) | 39% / 50% | 37% / 54% |
| vesicle | real label (5 volumes) | 3 | 0.51 | 0.54 | +0.03 (-0.26 to +0.26) | 65% / 60% | 42% / 38% |
| vesicle | real label (5 volumes) | 4 | 0.65 | 0.61 | -0.04 (-0.15 to +0.06) | 57% / 62% | 50% / 45% |
| vesicle | real label (5 volumes) | 5 | 0.44 | 0.72 | +0.28 (+0.14 to +0.39) | 30% / 40% | 35% / 55% |
