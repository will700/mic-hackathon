# E12: Accept one given 3D mask on the reference's word? (cross-fitted by volume, truth = vote)

## vesicle: 42 volumes, 336 masks, bad = true Dice below 0.815 (25% of masks)

| mode (target bad among accepted) | accepted | bad among accepted (95% over splits) | bad masks accepted |
|---|---|---|---|
| cautious (5%) | 43% | 5% (5% to 6%) | 9% |
| balanced (10%) | 49% | 11% (9% to 12%) | 20% |
| lenient (20%) | 65% | 20% (19% to 22%) | 53% |

## placenta: 16 volumes, 160 masks, bad = true Dice below 0.832 (25% of masks)

| mode (target bad among accepted) | accepted | bad among accepted (95% over splits) | bad masks accepted |
|---|---|---|---|
| cautious (5%) | 50% | 6% (6% to 6%) | 12% |
| balanced (10%) | 59% | 12% (10% to 13%) | 28% |
| lenient (20%) | 77% | 21% (19% to 23%) | 63% |

## Cut-offs on the reference's Dice, fitted on all loop and sealed volumes (for the app)

- vesicle: accept from {'cautious': 0.759, 'balanced': 0.754, 'lenient': 0.739}
- placenta: accept from {'cautious': 0.814, 'balanced': 0.803, 'lenient': 0.766}
