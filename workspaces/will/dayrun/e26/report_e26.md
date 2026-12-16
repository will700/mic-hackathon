# All given 3D volumes through the judge the app ships (67 volumes, all masks, full size)

## vesicle: 47 volumes

| mode | accept | review | reject |
|---|---|---|---|
| cautious | 47 | 0 | 0 |
| balanced | 47 | 0 | 0 |
| lenient | 47 | 0 | 0 |

- Same first mask as the draft CSV in 47 of 47 volumes; order agreement (Spearman) median 1.000, lowest 1.000 ([] below 0.99).
- labelled CryoET008: accept; first mask real Dice 0.881 (best 0.888, worst 0.810)
- labelled CryoET020: accept; first mask real Dice 0.869 (best 0.883, worst 0.802)
- labelled CryoET024: accept; first mask real Dice 0.875 (best 0.878, worst 0.801)
- labelled CryoET030: accept; first mask real Dice 0.900 (best 0.900, worst 0.802)
- labelled CryoET042: accept; first mask real Dice 0.884 (best 0.884, worst 0.790)
- Seconds per volume: median 5, max 9
- Not accepted (balanced): []

## placenta: 20 volumes

| mode | accept | review | reject |
|---|---|---|---|
| cautious | 17 | 3 | 0 |
| balanced | 17 | 3 | 0 |
| lenient | 17 | 3 | 0 |

- Same first mask as the draft CSV in 20 of 20 volumes; order agreement (Spearman) median 1.000, lowest 1.000 ([] below 0.99).
- labelled WL011: accept; first mask real Dice 0.888 (best 0.912, worst 0.727)
- labelled WL019: accept; first mask real Dice 0.936 (best 0.936, worst 0.819)
- Seconds per volume: median 22, max 22
- Not accepted (balanced): ['WL006', 'WL007', 'WL009']

For comparison, E19 (analysis script, agreement measured the same way): top bad in 0 of 58 loop/sealed volumes with all masks; floors vesicles 0.748, placenta 0.792.