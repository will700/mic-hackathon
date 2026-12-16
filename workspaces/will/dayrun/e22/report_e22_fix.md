# E22 fix: stricter Accept for vesicles, chosen inside volume folds (own model masks, truth = vote)

## vesicle, 1-2 masks: 14 volumes, 224 draws; bad = vote Dice below 0.815

Shipped (balanced): accepts 87%, bad among accepted 43%.

| mode (target) | cuts chosen in folds | held-out accepted | held-out bad among accepted | one cut on all volumes | given masks still accepted at that cut |
|---|---|---|---|---|---|
| cautious (5%) | 0.910, 0.919, 0.914, 0.903, 0.914 | 32% | 8% | 0.914 | 0% (shipped cut: 36%) |
| balanced (10%) | 0.887, 0.911, 0.887, 0.887, 0.903 | 36% | 12% | 0.899 | 0% (shipped cut: 38%) |
| lenient (20%) | 0.842, 0.886, 0.847, 0.843, 0.861 | 56% | 21% | 0.854 | 0% (shipped cut: 43%) |

## vesicle, 3+ masks: 42 volumes, 420 draws; bad = vote Dice below 0.815

Shipped (balanced): accepts 72%, bad among accepted 18%.

| mode (target) | cuts chosen in folds | held-out accepted | held-out bad among accepted | one cut on all volumes | given masks still accepted at that cut |
|---|---|---|---|---|---|
| cautious (5%) | 0.940, 0.930, 0.940, 0.940, 0.930 | 10% | 5% | 0.930 | 0% (shipped cut: 100%) |
| balanced (10%) | 0.850, 0.930, 0.840, 0.930, 0.930 | 22% | 13% | 0.930 | 0% (shipped cut: 100%) |
| lenient (20%) | 0.310, 0.700, 0.310, 0.700, 0.700 | 91% | 20% | 0.460 | 100% (shipped cut: 100%) |

## placenta, 1-2 masks: 5 volumes, 80 draws; bad = vote Dice below 0.832

Shipped (balanced): accepts 90%, bad among accepted 0%.

| mode (target) | cuts chosen in folds | held-out accepted | held-out bad among accepted | one cut on all volumes | given masks still accepted at that cut |
|---|---|---|---|---|---|
| cautious (5%) | 0.659, 0.497, 0.659, 0.594, 0.659 | 96% | 6% | 0.659 | 98% (shipped cut: 58%) |
| balanced (10%) | 0.516, 0.456, 0.497, 0.497, 0.516 | 98% | 8% | 0.456 | 100% (shipped cut: 62%) |
| lenient (20%) | 0.456, 0.456, 0.456, 0.456, 0.497 | 99% | 9% | 0.456 | 100% (shipped cut: 78%) |

## placenta, 3+ masks: 16 volumes, 160 draws; bad = vote Dice below 0.832

Shipped (balanced): accepts 74%, bad among accepted 2%.

| mode (target) | cuts chosen in folds | held-out accepted | held-out bad among accepted | one cut on all volumes | given masks still accepted at that cut |
|---|---|---|---|---|---|
| cautious (5%) | 0.440, 0.580, 0.700, 0.690, 0.690 | 96% | 5% | 0.640 | 100% (shipped cut: 94%) |
| balanced (10%) | 0.440, 0.420, 0.420, 0.420, 0.420 | 99% | 7% | 0.420 | 100% (shipped cut: 94%) |
| lenient (20%) | 0.440, 0.420, 0.420, 0.420, 0.420 | 99% | 7% | 0.420 | 100% (shipped cut: 94%) |
