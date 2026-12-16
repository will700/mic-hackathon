# E23: the shipped judge's Accept on lamella masks with real model mistakes (132 dev images, 42 sequences)

Bad = the accepted (top) mask's share of pixels equal to the corrected mask is below 0.9957, the worst quarter of the 3 given model masks (as the Accept was calibrated). Bad among accepted: per sequence (mean of each sequence's bad share among its accepts), interval from redrawing sequences. Calibration claim (given3, cross-fitted): balanced 5.9% bad.

Own model masks: 86% are below the line (given model masks: 25% by definition); below 99% right: own 54%, given models 11%.

| configuration | draws | mode (target) | accepted | bad among accepted, per sequence | per draw | below 99% right, per draw |
|---|---|---|---|---|---|---|
| one | 264 | cautious (5%) | 0% | - | - | - |
| one | 264 | balanced (10%) | 0% | - | - | - |
| one | 264 | lenient (20%) | 0% | - | - | - |
| given3 | 132 | cautious (5%) | 55% | 0.7% (0.0% to 2.1%), 24 seq | 1.4% | 0.0% |
| given3 | 132 | balanced (10%) | 62% | 2.7% (0.0% to 6.0%), 26 seq | 3.7% | 0.0% |
| given3 | 132 | lenient (20%) | 80% | 19.4% (8.7% to 30.9%), 34 seq | 13.2% | 0.9% |
| rand3 | 396 | cautious (5%) | 5% | 35.7% (9.5% to 66.7%), 7 seq | 38.1% | 0.0% |
| rand3 | 396 | balanced (10%) | 11% | 45.3% (18.8% to 71.8%), 7 seq | 42.9% | 0.0% |
| rand3 | 396 | lenient (20%) | 27% | 61.4% (43.4% to 79.0%), 17 seq | 58.3% | 0.0% |
| seeds3 | 132 | cautious (5%) | 1% | 0.0% (0.0% to 0.0%), 1 seq | 0.0% | 0.0% |
| seeds3 | 132 | balanced (10%) | 4% | 0.0% (0.0% to 0.0%), 1 seq | 0.0% | 0.0% |
| seeds3 | 132 | lenient (20%) | 5% | 0.0% (0.0% to 0.0%), 2 seq | 0.0% | 0.0% |
| all8 | 132 | cautious (5%) | 0% | - | - | - |
| all8 | 132 | balanced (10%) | 3% | 0.0% (0.0% to 0.0%), 1 seq | 0.0% | 0.0% |
| all8 | 132 | lenient (20%) | 17% | 54.3% (22.9% to 85.7%), 7 seq | 50.0% | 0.0% |
| g2o1 | 264 | cautious (5%) | 15% | 0.0% (0.0% to 0.0%), 12 seq | 0.0% | 0.0% |
| g2o1 | 264 | balanced (10%) | 23% | 12.9% (4.9% to 21.8%), 17 seq | 12.9% | 0.0% |
| g2o1 | 264 | lenient (20%) | 50% | 34.1% (20.6% to 47.5%), 24 seq | 29.5% | 0.8% |

10 worst accepted (balanced, own-mask configurations):

- img_0055 (c23) rand3, top l_8bit: 0.9919
- img_0132 (c05) rand3, top l_s1: 0.9927
- img_0127 (c06) rand3, top l_s0: 0.9928
- img_0055 (c23) rand3, top l_noaug: 0.9928
- img_0031 (c23) rand3, top l_8bit: 0.9930
- img_0128 (c14) rand3, top l_noaug: 0.9940
- img_0128 (c14) rand3, top l_noaug: 0.9940
- img_0107 (c44) rand3, top l_small: 0.9943
- img_0127 (c06) g2o1, top model_2: 0.9944
- img_0143 (c14) rand3, top l_noaug: 0.9946