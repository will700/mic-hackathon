# E23: the shipped judge's Accept on lamella masks with real model mistakes (132 dev images, 42 sequences)

Bad = the accepted (top) mask's share of pixels equal to the corrected mask is below 0.9957, the worst quarter of the 3 given model masks (as the Accept was calibrated). Bad among accepted: per sequence (mean of each sequence's bad share among its accepts), interval from redrawing sequences. Calibration claim (given3, cross-fitted): balanced 5.9% bad.

Own model masks: 86% are below the line (given model masks: 25% by definition); below 99% right: own 54%, given models 11%.

| configuration | draws | mode (target) | accepted | bad among accepted, per sequence | per draw | below 99% right, per draw |
|---|---|---|---|---|---|---|
| one | 264 | cautious (5%) | 0% | - | - | - |
| one | 264 | balanced (10%) | 0% | - | - | - |
| one | 264 | lenient (20%) | 0% | - | - | - |
| given3 | 132 | cautious (5%) | 56% | 0.0% (0.0% to 0.0%), 24 seq | 0.0% | 0.0% |
| given3 | 132 | balanced (10%) | 68% | 4.1% (0.0% to 11.7%), 29 seq | 2.2% | 0.0% |
| given3 | 132 | lenient (20%) | 82% | 10.9% (2.6% to 21.2%), 34 seq | 4.6% | 0.0% |
| rand3 | 396 | cautious (5%) | 7% | 38.1% (11.6% to 68.7%), 7 seq | 38.5% | 0.0% |
| rand3 | 396 | balanced (10%) | 11% | 46.6% (17.5% to 76.6%), 8 seq | 34.1% | 0.0% |
| rand3 | 396 | lenient (20%) | 28% | 58.0% (39.0% to 77.1%), 17 seq | 51.4% | 0.0% |
| seeds3 | 132 | cautious (5%) | 1% | 0.0% (0.0% to 0.0%), 1 seq | 0.0% | 0.0% |
| seeds3 | 132 | balanced (10%) | 4% | 0.0% (0.0% to 0.0%), 1 seq | 0.0% | 0.0% |
| seeds3 | 132 | lenient (20%) | 5% | 0.0% (0.0% to 0.0%), 2 seq | 0.0% | 0.0% |
| all8 | 132 | cautious (5%) | 1% | 0.0% (0.0% to 0.0%), 1 seq | 0.0% | 0.0% |
| all8 | 132 | balanced (10%) | 3% | 0.0% (0.0% to 0.0%), 1 seq | 0.0% | 0.0% |
| all8 | 132 | lenient (20%) | 17% | 37.1% (8.6% to 71.4%), 7 seq | 31.8% | 0.0% |
| g2o1 | 264 | cautious (5%) | 17% | 0.0% (0.0% to 0.0%), 14 seq | 0.0% | 0.0% |
| g2o1 | 264 | balanced (10%) | 30% | 3.2% (0.0% to 6.9%), 18 seq | 3.8% | 0.0% |
| g2o1 | 264 | lenient (20%) | 52% | 2.5% (0.3% to 5.2%), 26 seq | 4.4% | 0.0% |

10 worst accepted (balanced, own-mask configurations):

- img_0097 (c24) rand3, top l_s0: 0.9911
- img_0092 (c24) rand3, top l_8bit: 0.9913
- img_0031 (c23) rand3, top l_s0: 0.9927
- img_0055 (c23) rand3, top l_noaug: 0.9928
- img_0055 (c23) rand3, top l_noaug: 0.9928
- img_0132 (c05) rand3, top l_8bit: 0.9929
- img_0127 (c06) g2o1, top model_2: 0.9944
- img_0143 (c14) rand3, top l_noaug: 0.9946
- img_0007 (c06) rand3, top l_noaug: 0.9951
- img_0071 (c14) rand3, top l_s1: 0.9952