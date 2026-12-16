# E23: the shipped judge's Accept on lamella masks with real model mistakes (132 dev images, 42 sequences)

Bad = the accepted (top) mask's share of pixels equal to the corrected mask is below 0.9957, the worst quarter of the 3 given model masks (as the Accept was calibrated). Bad among accepted: per sequence (mean of each sequence's bad share among its accepts), interval from redrawing sequences. Calibration claim (given3, cross-fitted): balanced 5.9% bad.

Own model masks: 86% are below the line (given model masks: 25% by definition); below 99% right: own 54%, given models 11%.

| configuration | draws | mode (target) | accepted | bad among accepted, per sequence | per draw | below 99% right, per draw |
|---|---|---|---|---|---|---|
| one | 264 | cautious (5%) | 0% | - | - | - |
| one | 264 | balanced (10%) | 0% | - | - | - |
| one | 264 | lenient (20%) | 0% | - | - | - |
| given3 | 132 | cautious (5%) | 55% | 0.7% (0.0% to 2.1%), 24 seq | 1.4% | 0.0% |
| given3 | 132 | balanced (10%) | 63% | 2.6% (0.0% to 5.7%), 27 seq | 3.6% | 0.0% |
| given3 | 132 | lenient (20%) | 80% | 15.3% (5.3% to 26.0%), 34 seq | 10.4% | 0.0% |
| rand3 | 396 | cautious (5%) | 6% | 38.1% (11.9% to 69.0%), 7 seq | 40.9% | 0.0% |
| rand3 | 396 | balanced (10%) | 11% | 50.3% (24.5% to 78.1%), 8 seq | 38.1% | 0.0% |
| rand3 | 396 | lenient (20%) | 27% | 63.3% (44.9% to 80.8%), 17 seq | 55.6% | 0.0% |
| seeds3 | 132 | cautious (5%) | 1% | 0.0% (0.0% to 0.0%), 1 seq | 0.0% | 0.0% |
| seeds3 | 132 | balanced (10%) | 4% | 0.0% (0.0% to 0.0%), 1 seq | 0.0% | 0.0% |
| seeds3 | 132 | lenient (20%) | 5% | 0.0% (0.0% to 0.0%), 2 seq | 0.0% | 0.0% |
| all8 | 132 | cautious (5%) | 0% | - | - | - |
| all8 | 132 | balanced (10%) | 3% | 0.0% (0.0% to 0.0%), 1 seq | 0.0% | 0.0% |
| all8 | 132 | lenient (20%) | 17% | 37.1% (8.6% to 71.4%), 7 seq | 31.8% | 0.0% |
| g2o1 | 264 | cautious (5%) | 16% | 0.0% (0.0% to 0.0%), 13 seq | 0.0% | 0.0% |
| g2o1 | 264 | balanced (10%) | 26% | 8.2% (2.0% to 15.8%), 17 seq | 10.3% | 0.0% |
| g2o1 | 264 | lenient (20%) | 51% | 15.0% (7.5% to 23.2%), 25 seq | 16.4% | 0.0% |

10 worst accepted (balanced, own-mask configurations):

- img_0092 (c24) rand3, top l_8bit: 0.9913
- img_0132 (c05) rand3, top l_s1: 0.9927
- img_0055 (c23) rand3, top l_noaug: 0.9928
- img_0055 (c23) rand3, top l_noaug: 0.9928
- img_0031 (c23) rand3, top l_8bit: 0.9930
- img_0107 (c44) rand3, top l_small: 0.9943
- img_0127 (c06) g2o1, top model_2: 0.9944
- img_0143 (c14) rand3, top l_noaug: 0.9946
- img_0143 (c14) g2o1, top l_noaug: 0.9946
- img_0143 (c14) rand3, top l_noaug: 0.9946