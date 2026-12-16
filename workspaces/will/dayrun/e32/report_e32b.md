# E32b: a lab's own Accept limit, per model, from good / not good answers (target 10% bad; truth = vote, fair line)

## vesicle: 42 volumes; bad = vote Dice below 0.797

| model | bad overall | accept all | shipped limit: accepted / bad | k | answers wrong | lab limit: accepted (median) / bad (median, 90th) | draws over 10% bad |
|---|---|---|---|---|---|---|---|
| u2d_3dir | 100% | 100% / 100% | 0% / nan% | 3 | 0% | 0% / nan%, nan% | 0% |
| | | | | 5 | 0% | 0% / nan%, nan% | 0% |
| | | | | 5 | 10% | 0% / 100%, 100% | 100% |
| | | | | 5 | 20% | 0% / 100%, 100% | 100% |
| | | | | 10 | 0% | 0% / nan%, nan% | 0% |
| u2d_lowres | 33% | 100% / 33% | 88% / 24% | 3 | 0% | 49% / 5%, 7% | 0% |
| | | | | 5 | 0% | 57% / 5%, 8% | 0% |
| | | | | 5 | 10% | 49% / 5%, 8% | 5% |
| | | | | 5 | 20% | 32% / 4%, 12% | 11% |
| | | | | 10 | 0% | 56% / 6%, 9% | 6% |
| u2d_s0 | 19% | 100% / 19% | 100% / 19% | 3 | 0% | 59% / 0%, 6% | 6% |
| | | | | 5 | 0% | 68% / 0%, 6% | 6% |
| | | | | 5 | 10% | 59% / 0%, 3% | 5% |
| | | | | 5 | 20% | 41% / 0%, 7% | 8% |
| | | | | 10 | 0% | 75% / 0%, 17% | 22% |
| u2d_s1 | 19% | 100% / 19% | 100% / 19% | 3 | 0% | 59% / 0%, 0% | 2% |
| | | | | 5 | 0% | 65% / 0%, 6% | 4% |
| | | | | 5 | 10% | 59% / 0%, 6% | 6% |
| | | | | 5 | 20% | 41% / 0%, 7% | 8% |
| | | | | 10 | 0% | 75% / 0%, 19% | 22% |
| u2d_s2 | 21% | 100% / 21% | 100% / 21% | 3 | 0% | 59% / 0%, 0% | 0% |
| | | | | 5 | 0% | 65% / 0%, 0% | 0% |
| | | | | 5 | 10% | 57% / 0%, 3% | 3% |
| | | | | 5 | 20% | 45% / 0%, 3% | 6% |
| | | | | 10 | 0% | 75% / 0%, 17% | 17% |
| u2d_short | 31% | 100% / 31% | 95% / 28% | 3 | 0% | 46% / 0%, 2% | 6% |
| | | | | 5 | 0% | 54% / 0%, 5% | 10% |
| | | | | 5 | 10% | 51% / 0%, 13% | 11% |
| | | | | 5 | 20% | 38% / 0%, 14% | 13% |
| | | | | 10 | 0% | 59% / 0%, 16% | 15% |
| u2d_small | 21% | 100% / 21% | 100% / 21% | 3 | 0% | 59% / 0%, 3% | 0% |
| | | | | 5 | 0% | 65% / 0%, 4% | 0% |
| | | | | 5 | 10% | 57% / 0%, 4% | 3% |
| | | | | 5 | 20% | 41% / 0%, 6% | 6% |
| | | | | 10 | 0% | 75% / 4%, 18% | 15% |
| u3d_few | 90% | 100% / 90% | 60% / 84% | 3 | 0% | 0% / 0%, 40% | 38% |
| | | | | 5 | 0% | 0% / 0%, 50% | 43% |
| | | | | 5 | 10% | 0% / 0%, 67% | 44% |
| | | | | 5 | 20% | 0% / 37%, 79% | 61% |
| | | | | 10 | 0% | 0% / 0%, 50% | 35% |
| u3d_long | 38% | 100% / 38% | 90% / 32% | 3 | 0% | 38% / 0%, 8% | 0% |
| | | | | 5 | 0% | 49% / 0%, 9% | 0% |
| | | | | 5 | 10% | 38% / 0%, 9% | 6% |
| | | | | 5 | 20% | 32% / 0%, 8% | 7% |
| | | | | 10 | 0% | 53% / 0%, 11% | 10% |
| u3d_s0 | 43% | 100% / 43% | 90% / 37% | 3 | 0% | 35% / 0%, 5% | 8% |
| | | | | 5 | 0% | 43% / 0%, 10% | 10% |
| | | | | 5 | 10% | 35% / 0%, 12% | 11% |
| | | | | 5 | 20% | 30% / 0%, 12% | 11% |
| | | | | 10 | 0% | 50% / 6%, 14% | 12% |
| u3d_s1 | 50% | 100% / 50% | 88% / 43% | 3 | 0% | 28% / 0%, 6% | 7% |
| | | | | 5 | 0% | 35% / 0%, 20% | 18% |
| | | | | 5 | 10% | 32% / 0%, 20% | 14% |
| | | | | 5 | 20% | 24% / 0%, 26% | 19% |
| | | | | 10 | 0% | 38% / 0%, 20% | 10% |

Models whose median lab ends above 10% bad, and the median over models of accepted / bad:

- k = 3, answers wrong 0%: 0 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 1; accepted (median over models) 46%, bad 0%
- k = 3, answers wrong 10%: 2 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 2; accepted (median over models) 40%, bad 0%
- k = 3, answers wrong 20%: 2 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 3; accepted (median over models) 36%, bad 0%
- k = 5, answers wrong 0%: 0 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 1; accepted (median over models) 54%, bad 0%
- k = 5, answers wrong 10%: 1 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 2; accepted (median over models) 49%, bad 0%
- k = 5, answers wrong 20%: 2 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 2; accepted (median over models) 32%, bad 0%
- k = 10, answers wrong 0%: 0 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 3; accepted (median over models) 56%, bad 0%
- k = 10, answers wrong 10%: 1 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 2; accepted (median over models) 44%, bad 0%
- k = 10, answers wrong 20%: 2 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 2; accepted (median over models) 28%, bad 0%

## placenta: 16 volumes; bad = vote Dice below 0.835

| model | bad overall | accept all | shipped limit: accepted / bad | k | answers wrong | lab limit: accepted (median) / bad (median, 90th) | draws over 10% bad |
|---|---|---|---|---|---|---|---|
| u2d_3dir | 6% | 100% / 6% | 94% / 0% | 3 | 0% | 77% / 0%, 0% | 0% |
| | | | | 5 | 0% | 82% / 0%, 0% | 0% |
| | | | | 5 | 10% | 73% / 0%, 0% | 0% |
| | | | | 5 | 20% | 36% / 0%, 0% | 0% |
| | | | | 10 | 0% | 100% / 0%, 0% | 0% |
| u2d_lowres | 100% | 100% / 100% | 0% / nan% | 3 | 0% | 0% / nan%, nan% | 0% |
| | | | | 5 | 0% | 0% / nan%, nan% | 0% |
| | | | | 5 | 10% | 0% / 100%, 100% | 100% |
| | | | | 5 | 20% | 0% / 100%, 100% | 100% |
| | | | | 10 | 0% | 0% / nan%, nan% | 0% |
| u2d_s0 | 12% | 100% / 12% | 94% / 7% | 3 | 0% | 69% / 0%, 0% | 0% |
| | | | | 5 | 0% | 73% / 0%, 0% | 0% |
| | | | | 5 | 10% | 68% / 0%, 0% | 0% |
| | | | | 5 | 20% | 36% / 0%, 0% | 0% |
| | | | | 10 | 0% | 83% / 0%, 17% | 24% |
| u2d_s1 | 12% | 100% / 12% | 94% / 7% | 3 | 0% | 69% / 0%, 0% | 0% |
| | | | | 5 | 0% | 73% / 0%, 0% | 0% |
| | | | | 5 | 10% | 68% / 0%, 0% | 0% |
| | | | | 5 | 20% | 36% / 0%, 0% | 0% |
| | | | | 10 | 0% | 83% / 0%, 17% | 24% |
| u2d_s2 | 12% | 100% / 12% | 94% / 7% | 3 | 0% | 69% / 0%, 0% | 0% |
| | | | | 5 | 0% | 73% / 0%, 0% | 0% |
| | | | | 5 | 10% | 68% / 0%, 0% | 0% |
| | | | | 5 | 20% | 36% / 0%, 0% | 0% |
| | | | | 10 | 0% | 83% / 0%, 17% | 24% |
| u2d_short | 12% | 100% / 12% | 94% / 7% | 3 | 0% | 69% / 0%, 8% | 0% |
| | | | | 5 | 0% | 73% / 0%, 10% | 0% |
| | | | | 5 | 10% | 64% / 0%, 10% | 0% |
| | | | | 5 | 20% | 36% / 0%, 9% | 0% |
| | | | | 10 | 0% | 83% / 0%, 17% | 34% |
| u2d_small | 12% | 100% / 12% | 94% / 7% | 3 | 0% | 69% / 0%, 0% | 0% |
| | | | | 5 | 0% | 73% / 0%, 0% | 0% |
| | | | | 5 | 10% | 68% / 0%, 0% | 0% |
| | | | | 5 | 20% | 36% / 0%, 0% | 0% |
| | | | | 10 | 0% | 83% / 0%, 17% | 24% |
| u3d_few | 12% | 100% / 12% | 94% / 7% | 3 | 0% | 69% / 0%, 8% | 0% |
| | | | | 5 | 0% | 73% / 0%, 10% | 0% |
| | | | | 5 | 10% | 64% / 0%, 10% | 0% |
| | | | | 5 | 20% | 36% / 0%, 9% | 0% |
| | | | | 10 | 0% | 83% / 0%, 20% | 39% |
| u3d_long | 12% | 100% / 12% | 88% / 0% | 3 | 0% | 69% / 0%, 0% | 0% |
| | | | | 5 | 0% | 73% / 0%, 0% | 0% |
| | | | | 5 | 10% | 64% / 0%, 0% | 0% |
| | | | | 5 | 20% | 41% / 0%, 0% | 0% |
| | | | | 10 | 0% | 83% / 0%, 17% | 24% |
| u3d_s0 | 19% | 100% / 19% | 88% / 7% | 3 | 0% | 62% / 0%, 9% | 0% |
| | | | | 5 | 0% | 64% / 0%, 11% | 14% |
| | | | | 5 | 10% | 55% / 0%, 10% | 8% |
| | | | | 5 | 20% | 36% / 0%, 10% | 7% |
| | | | | 10 | 0% | 83% / 0%, 33% | 32% |
| u3d_s1 | 12% | 100% / 12% | 88% / 0% | 3 | 0% | 69% / 0%, 0% | 0% |
| | | | | 5 | 0% | 73% / 0%, 0% | 0% |
| | | | | 5 | 10% | 64% / 0%, 0% | 0% |
| | | | | 5 | 20% | 41% / 0%, 0% | 0% |
| | | | | 10 | 0% | 83% / 0%, 17% | 28% |

Models whose median lab ends above 10% bad, and the median over models of accepted / bad:

- k = 3, answers wrong 0%: 0 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 0; accepted (median over models) 69%, bad 0%
- k = 3, answers wrong 10%: 1 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 1; accepted (median over models) 62%, bad 0%
- k = 3, answers wrong 20%: 1 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 1; accepted (median over models) 38%, bad 0%
- k = 5, answers wrong 0%: 0 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 0; accepted (median over models) 73%, bad 0%
- k = 5, answers wrong 10%: 1 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 1; accepted (median over models) 64%, bad 0%
- k = 5, answers wrong 20%: 1 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 1; accepted (median over models) 36%, bad 0%
- k = 10, answers wrong 0%: 0 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 9; accepted (median over models) 83%, bad 0%
- k = 10, answers wrong 10%: 1 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 3; accepted (median over models) 67%, bad 0%
- k = 10, answers wrong 20%: 1 of 11 models with the median lab above 10%; models where over 20% of labs end above 10%: 1; accepted (median over models) 33%, bad 0%
