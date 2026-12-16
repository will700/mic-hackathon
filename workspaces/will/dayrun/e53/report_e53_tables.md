# E53 tables: judge_v6_fixes against judge_v6, end to end with the shipped @loop weights

Copy check: 8 of 8 cases give the same order with a 0/255 copy added.

| object | truth | masks | v6 order | fixes order | difference (95% interval) | first is best: v6 / fixes | accepted: v6 / fixes |
|---|---|---|---|---|---|---|---|
| vesicle | leave-one-out Dice (14 volumes) | 3 | 0.63 | 0.65 | +0.02 (-0.06 to +0.09) | 73% / 68% | 49% / 48% |
| vesicle | leave-one-out Dice (14 volumes) | 4 | 0.65 | 0.71 | +0.06 (-0.01 to +0.13) | 62% / 56% | 54% / 52% |
| vesicle | leave-one-out Dice (14 volumes) | 5 | 0.30 | 0.72 | +0.42 (+0.32 to +0.51) | 39% / 50% | 37% / 54% |
| vesicle | real label (5 volumes) | 3 | 0.51 | 0.54 | +0.03 (-0.24 to +0.26) | 65% / 60% | 42% / 38% |
| vesicle | real label (5 volumes) | 4 | 0.65 | 0.61 | -0.04 (-0.15 to +0.06) | 57% / 62% | 50% / 45% |
| vesicle | real label (5 volumes) | 5 | 0.44 | 0.72 | +0.28 (+0.14 to +0.39) | 30% / 40% | 35% / 55% |