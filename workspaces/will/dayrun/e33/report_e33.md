# E33: truth lost by the shipped judge's first mask against the best in the draw (real model masks; truth = vote for 3D, corrected mask for lamella)

| dataset | draw | draws (units) | lost by the first mask | lost by a random pick | first is the best |
|---|---|---|---|---|---|
| lamella | all8 | 132 (42) | 0.0208 (0.0091 to 0.0382) | 0.0257 | 21% |
| lamella | g2o1 | 264 (42) | 0.0026 (0.0013 to 0.0043) | 0.0132 | 52% |
| lamella | given3 | 132 (42) | 0.0013 (0.0006 to 0.0023) | 0.0025 | 38% |
| lamella | rand3 | 396 (42) | 0.0116 (0.0057 to 0.0189) | 0.0204 | 53% |
| lamella | seeds3 | 132 (42) | 0.0248 (0.0091 to 0.0449) | 0.0396 | 38% |
| placenta | all11 | 16 (16) | 0.031 (0.008 to 0.066) | 0.076 | 25% |
| placenta | fam3 | 16 (16) | 0.004 (0.001 to 0.010) | 0.007 | 38% |
| placenta | g2o1 | 48 (16) | 0.020 (0.006 to 0.040) | 0.066 | 67% |
| placenta | rand3 | 80 (16) | 0.020 (0.008 to 0.036) | 0.040 | 43% |
| placenta | two | 25 (5) | 0.002 (0.000 to 0.006) | 0.074 | 76% |
| vesicle | all11 | 42 (42) | 0.031 (0.023 to 0.040) | 0.110 | 12% |
| vesicle | fam3 | 42 (42) | 0.003 (0.002 to 0.004) | 0.004 | 40% |
| vesicle | g2o1 | 126 (42) | 0.012 (0.008 to 0.015) | 0.060 | 57% |
| vesicle | rand3 | 210 (42) | 0.010 (0.007 to 0.014) | 0.075 | 85% |
| vesicle | two | 70 (14) | 0.000 (0.000 to 0.000) | 0.031 | 100% |

Lamella values are shares of pixels (0.0010 = 0.1% of the image); 3D values are Dice. Units: volumes (3D) or milling sequences (lamella).