# E22: the shipped judge's Accept on masks with real model mistakes (our own 11 models per volume)

`judge_with_reference_accept` unchanged. Accepted = the verdict is accept; the accepted mask = the judge's top mask. Bad among accepted, each volume once (mean over volumes of the volume's bad share among its accepted draws, then over volumes that had an accept); 95% interval from redrawing volumes.

## vesicle: 41 volumes (loop + sealed; one and two masks on sealed only); bad line (E12) = vote Dice below 0.815

| configuration | draws | mode | accepted | bad among accepted, E12 line | below 0.75 | below 0.70 |
|---|---|---|---|---|---|---|
| one | 154 (14 vol) | cautious (target 5%) | 83% | 48% (30% to 67%) | 24% (7% to 43%) | 8% (1% to 16%) |
| one | 154 (14 vol) | balanced (target 10%) | 83% | 48% (30% to 67%) | 24% (7% to 43%) | 8% (1% to 16%) |
| one | 154 (14 vol) | lenient (target 20%) | 84% | 48% (30% to 67%) | 24% (7% to 43%) | 8% (1% to 17%) |
| two | 70 (14 vol) | cautious (target 5%) | 94% | 46% (27% to 66%) | 20% (4% to 40%) | 7% (1% to 14%) |
| two | 70 (14 vol) | balanced (target 10%) | 94% | 46% (27% to 66%) | 20% (4% to 40%) | 7% (1% to 14%) |
| two | 70 (14 vol) | lenient (target 20%) | 96% | 46% (27% to 66%) | 21% (4% to 41%) | 8% (1% to 16%) |
| rand3 | 205 (41 vol) | cautious (target 5%) | 80% | 22% (12% to 35%) | 8% (2% to 16%) | 1% (0% to 2%) |
| rand3 | 205 (41 vol) | balanced (target 10%) | 80% | 22% (12% to 35%) | 8% (2% to 16%) | 1% (0% to 2%) |
| rand3 | 205 (41 vol) | lenient (target 20%) | 80% | 22% (12% to 35%) | 8% (2% to 16%) | 1% (0% to 2%) |
| fam3 | 41 (41 vol) | cautious (target 5%) | 100% | 20% (7% to 32%) | 5% (0% to 12%) | 0% (0% to 0%) |
| fam3 | 41 (41 vol) | balanced (target 10%) | 100% | 20% (7% to 32%) | 5% (0% to 12%) | 0% (0% to 0%) |
| fam3 | 41 (41 vol) | lenient (target 20%) | 100% | 20% (7% to 32%) | 5% (0% to 12%) | 0% (0% to 0%) |
| all11 | 41 (41 vol) | cautious (target 5%) | 95% | 28% (15% to 41%) | 10% (3% to 21%) | 3% (0% to 8%) |
| all11 | 41 (41 vol) | balanced (target 10%) | 95% | 28% (15% to 41%) | 10% (3% to 21%) | 3% (0% to 8%) |
| all11 | 41 (41 vol) | lenient (target 20%) | 95% | 28% (15% to 41%) | 10% (3% to 21%) | 3% (0% to 8%) |
| g2o1 | 123 (41 vol) | cautious (target 5%) | 42% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| g2o1 | 123 (41 vol) | balanced (target 10%) | 42% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| g2o1 | 123 (41 vol) | lenient (target 20%) | 42% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |

One mask, by recipe (balanced): accepted share and mean vote Dice of the accepted / rejected

| recipe | accepted | Dice accepted | Dice not accepted |
|---|---|---|---|
| u2d_3dir | 0% | nan | 0.164 |
| u2d_lowres | 93% | 0.795 | 0.676 |
| u2d_s0 | 100% | 0.851 | nan |
| u2d_s1 | 100% | 0.844 | nan |
| u2d_s2 | 100% | 0.848 | nan |
| u2d_short | 93% | 0.808 | 0.653 |
| u2d_small | 100% | 0.838 | nan |
| u3d_few | 64% | 0.760 | 0.559 |
| u3d_long | 93% | 0.799 | 0.612 |
| u3d_s0 | 86% | 0.787 | 0.601 |
| u3d_s1 | 86% | 0.782 | 0.531 |

10 worst accepted (balanced):

- CryoET027 two top u3d_s0: vote Dice 0.578
- CryoET027 one top u3d_s0: vote Dice 0.578
- CryoET027 one top u3d_long: vote Dice 0.606
- CryoET009 one top u3d_long: vote Dice 0.681
- CryoET041 rand3 top u3d_s0: vote Dice 0.681
- CryoET009 one top u3d_s1: vote Dice 0.685
- CryoET009 two top u3d_s1: vote Dice 0.685
- CryoET004 one top u3d_s0: vote Dice 0.691
- CryoET004 two top u3d_s0: vote Dice 0.691
- CryoET010 one top u2d_small: vote Dice 0.691

Labelled volumes (5), real labels, nothing chosen from them:

- all11: 5 draws, balanced accepts 100%; accepted top real Dice min 0.753, median 0.805; not accepted median nan
- fam3: 5 draws, balanced accepts 100%; accepted top real Dice min 0.768, median 0.857; not accepted median nan
- g2o1: 15 draws, balanced accepts 13%; accepted top real Dice min 0.866, median 0.881; not accepted median 0.869
- one: 55 draws, balanced accepts 78%; accepted top real Dice min 0.611, median 0.805; not accepted median 0.489
- rand3: 25 draws, balanced accepts 52%; accepted top real Dice min 0.768, median 0.857; not accepted median 0.784
- two: 25 draws, balanced accepts 88%; accepted top real Dice min 0.680, median 0.811; not accepted median 0.608

## placenta: 8 volumes (loop + sealed; one and two masks on sealed only); bad line (E12) = vote Dice below 0.832

| configuration | draws | mode | accepted | bad among accepted, E12 line | below 0.75 | below 0.70 |
|---|---|---|---|---|---|---|
| one | 22 (2 vol) | cautious (target 5%) | 91% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| one | 22 (2 vol) | balanced (target 10%) | 91% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| one | 22 (2 vol) | lenient (target 20%) | 91% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| two | 10 (2 vol) | cautious (target 5%) | 100% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| two | 10 (2 vol) | balanced (target 10%) | 100% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| two | 10 (2 vol) | lenient (target 20%) | 100% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| rand3 | 40 (8 vol) | cautious (target 5%) | 72% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| rand3 | 40 (8 vol) | balanced (target 10%) | 72% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| rand3 | 40 (8 vol) | lenient (target 20%) | 72% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| fam3 | 8 (8 vol) | cautious (target 5%) | 88% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| fam3 | 8 (8 vol) | balanced (target 10%) | 88% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| fam3 | 8 (8 vol) | lenient (target 20%) | 88% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| all11 | 8 (8 vol) | cautious (target 5%) | 88% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| all11 | 8 (8 vol) | balanced (target 10%) | 88% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| all11 | 8 (8 vol) | lenient (target 20%) | 88% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| g2o1 | 24 (8 vol) | cautious (target 5%) | 50% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| g2o1 | 24 (8 vol) | balanced (target 10%) | 50% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| g2o1 | 24 (8 vol) | lenient (target 20%) | 50% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |

One mask, by recipe (balanced): accepted share and mean vote Dice of the accepted / rejected

| recipe | accepted | Dice accepted | Dice not accepted |
|---|---|---|---|
| u2d_3dir | 100% | 0.961 | nan |
| u2d_lowres | 0% | nan | 0.510 |
| u2d_s0 | 100% | 0.950 | nan |
| u2d_s1 | 100% | 0.952 | nan |
| u2d_s2 | 100% | 0.950 | nan |
| u2d_short | 100% | 0.947 | nan |
| u2d_small | 100% | 0.948 | nan |
| u3d_few | 100% | 0.955 | nan |
| u3d_long | 100% | 0.962 | nan |
| u3d_s0 | 100% | 0.956 | nan |
| u3d_s1 | 100% | 0.954 | nan |

10 worst accepted (balanced):

- WL004 g2o1 top u2d_s0: vote Dice 0.865
- WL004 rand3 top u2d_s0: vote Dice 0.865
- WL004 fam3 top u2d_s0: vote Dice 0.865
- WL004 rand3 top u2d_s0: vote Dice 0.865
- WL004 all11 top u2d_s0: vote Dice 0.865
- WL009 rand3 top u2d_s0: vote Dice 0.867
- WL009 fam3 top u2d_s0: vote Dice 0.867
- WL009 rand3 top u2d_s0: vote Dice 0.867
- WL004 rand3 top u2d_3dir: vote Dice 0.877
- WL004 rand3 top u2d_3dir: vote Dice 0.877
