# E51: judge v6 with two lamella masks: independent recheck of its 80.1% pair accuracy

_16 Dec 2026, 20:12 UK, Will's day run (headless Claude). Status: done. Code `pairs_v6.py` (judge_v6._few_lamella unchanged; use_models=False gives the same order, the reference only draws the map); rows `e51_rows.csv`._

**Answer: the number reproduces exactly: 80.1% of 396 pairs of given model masks (78.0% per sequence, 95% interval 69.8 to 85.2%, 42 sequences).** It beats `fit_edge` alone (the day run's earlier two-mask pick, 73.2% here) by +4.5 points per sequence, but the interval crosses zero (-2.5 to +12.1); against its four shape features alone also +4.5 (-0.1 to +9.3). On 16-bit images (19 images, 6 sequences) 68%, where `fit_edge` is at luck (51% per pair). Quote 78% per sequence with its interval. The feature scales (`LAMELLA_1M_STATS`) were fitted on these 132 images; that the features were chosen in folds is v6's claim, not rechecked here.

396 pairs, 132 images, 42 sequences.

| images | rule | per pair | per sequence (95% interval) |
|---|---|---|---|
| all | v6 | 80.1% | 78.0% (69.8% to 85.2%) |
| all | edge | 73.2% | 73.5% (65.3% to 81.1%) |
| all | physics | 75.3% | 73.6% (66.7% to 80.2%) |
| 8-bit | v6 | 82.0% | 79.6% (71.9% to 87.3%) |
| 8-bit | edge | 77.0% | 75.4% (66.8% to 83.6%) |
| 8-bit | physics | 75.8% | 74.2% (66.9% to 80.7%) |
| 16-bit | v6 | 68.4% | 68.5% (37.0% to 92.6%) |
| 16-bit | edge | 50.9% | 62.3% (39.5% to 83.3%) |
| 16-bit | physics | 71.9% | 69.4% (38.9% to 91.7%) |