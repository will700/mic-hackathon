# E30: the general judge on nuclei (BBBC038 / DSB 2018, 120 images, 10 candidates each; truth = labelled nuclei)

| judge | spot (worst quarter) | order inside an image | picks a mask within 0.02 Dice of the best |
|---|---|---|---|
| 1 mask (loose pieces + borders on edges) | 0.86 (0.82 to 0.90) | 0.56 (0.51 to 0.61) | 65% |
| all 10 masks (agreement) | 0.88 (0.81 to 0.95) | 0.74 (0.68 to 0.79) | 48% |

Candidates, mean Dice with the truth: otsu 0.85, otsu_open 0.85, cellpose_nuclei 0.84, isodata 0.83, li 0.83, cellpose_cyto 0.80, yen 0.72, mean 0.67, triangle 0.53, local 0.39
Worst-quarter line: Dice below 0.65.