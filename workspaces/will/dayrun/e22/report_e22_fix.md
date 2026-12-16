# E22 fix: stricter Accept for vesicles, chosen inside volume folds (own model masks, truth = vote)

## vesicle, 1-2 masks: 14 volumes, 224 draws; bad = vote Dice below 0.797

Shipped (balanced): accepts 87%, bad among accepted 33%.

| mode (target) | cuts chosen in folds | held-out accepted | held-out bad among accepted | one cut on all volumes | given masks still accepted at that cut |
|---|---|---|---|---|---|
| cautious (5%) | 0.904, 0.911, 0.910, 0.903, 0.910 | 32% | 6% | 0.910 | 0% (shipped cut: 38%) |
| balanced (10%) | 0.872, 0.903, 0.886, 0.887, 0.899 | 39% | 14% | 0.887 | 0% (shipped cut: 40%) |
| lenient (20%) | 0.791, 0.862, 0.809, 0.802, 0.830 | 67% | 21% | 0.812 | 0% (shipped cut: 49%) |

## vesicle, 3+ masks: 42 volumes, 420 draws; bad = vote Dice below 0.797

Shipped (balanced): accepts 72%, bad among accepted 16%.

| mode (target) | cuts chosen in folds | held-out accepted | held-out bad among accepted | one cut on all volumes | given masks still accepted at that cut |
|---|---|---|---|---|---|
| cautious (5%) | 0.940, 0.930, 0.940, 0.940, 0.930 | 10% | 5% | 0.930 | 0% (shipped cut: 100%) |
| balanced (10%) | 0.830, 0.840, 0.820, 0.830, 0.830 | 46% | 9% | 0.830 | 0% (shipped cut: 100%) |
| lenient (20%) | 0.310, 0.310, 0.310, 0.340, 0.310 | 100% | 17% | 0.310 | 100% (shipped cut: 100%) |

## placenta, 1-2 masks: 5 volumes, 80 draws; bad = vote Dice below 0.835

Shipped (balanced): accepts 90%, bad among accepted 0%.

| mode (target) | cuts chosen in folds | held-out accepted | held-out bad among accepted | one cut on all volumes | given masks still accepted at that cut |
|---|---|---|---|---|---|
| cautious (5%) | 0.659, 0.497, 0.659, 0.594, 0.659 | 96% | 6% | 0.659 | 98% (shipped cut: 58%) |
| balanced (10%) | 0.516, 0.456, 0.497, 0.497, 0.516 | 98% | 8% | 0.456 | 100% (shipped cut: 62%) |
| lenient (20%) | 0.456, 0.456, 0.456, 0.456, 0.497 | 99% | 9% | 0.456 | 100% (shipped cut: 78%) |

## placenta, 3+ masks: 16 volumes, 160 draws; bad = vote Dice below 0.835

Shipped (balanced): accepts 74%, bad among accepted 2%.

| mode (target) | cuts chosen in folds | held-out accepted | held-out bad among accepted | one cut on all volumes | given masks still accepted at that cut |
|---|---|---|---|---|---|
| cautious (5%) | 0.440, 0.640, 0.720, 0.720, 0.720 | 94% | 6% | 0.690 | 100% (shipped cut: 94%) |
| balanced (10%) | 0.440, 0.420, 0.420, 0.420, 0.420 | 99% | 8% | 0.420 | 100% (shipped cut: 94%) |
| lenient (20%) | 0.440, 0.420, 0.420, 0.420, 0.420 | 99% | 8% | 0.420 | 100% (shipped cut: 94%) |
