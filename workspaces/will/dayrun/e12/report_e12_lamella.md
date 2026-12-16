# E12b: Accept one given lamella model mask? (396 masks; bad = pixel agreement below 0.9956; cross-fitted over the 5 dev folds)

| score | mode | accepted | bad among accepted | bad masks accepted |
|---|---|---|---|---|
| shape_frag | cautious (5%) | 14% | 17% | 9% |
| shape_frag | balanced (10%) | 70% | 11% | 30% |
| shape_frag | lenient (20%) | 93% | 20% | 76% |
| e3_ens_dice | cautious (5%) | 52% | 7% | 14% |
| e3_ens_dice | balanced (10%) | 69% | 13% | 36% |
| e3_ens_dice | lenient (20%) | 82% | 21% | 70% |
| avg | cautious (5%) | 44% | 7% | 12% |
| avg | balanced (10%) | 77% | 11% | 33% |
| avg | lenient (20%) | 93% | 19% | 72% |