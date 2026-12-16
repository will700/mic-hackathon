# E22: the shipped judge's Accept on masks with real model mistakes (our own 11 models per volume)

`judge_with_reference_accept` unchanged. Accepted = the verdict is accept; the accepted mask = the judge's top mask. Bad among accepted, each volume once (mean over volumes of the volume's bad share among its accepted draws, then over volumes that had an accept); 95% interval from redrawing volumes.

## vesicle: 42 volumes (loop + sealed; one and two masks on sealed only); bad line (E12) = vote Dice below 0.815

| configuration | draws | mode | accepted | bad among accepted, E12 line | below 0.75 | below 0.70 |
|---|---|---|---|---|---|---|
| one | 154 (14 vol) | cautious (target 5%) | 83% | 48% (30% to 67%) | 24% (7% to 43%) | 8% (1% to 16%) |
| one | 154 (14 vol) | balanced (target 10%) | 83% | 48% (30% to 67%) | 24% (7% to 43%) | 8% (1% to 16%) |
| one | 154 (14 vol) | lenient (target 20%) | 84% | 48% (30% to 67%) | 24% (7% to 43%) | 8% (1% to 17%) |
| two | 70 (14 vol) | cautious (target 5%) | 94% | 46% (27% to 66%) | 20% (4% to 40%) | 7% (1% to 14%) |
| two | 70 (14 vol) | balanced (target 10%) | 94% | 46% (27% to 66%) | 20% (4% to 40%) | 7% (1% to 14%) |
| two | 70 (14 vol) | lenient (target 20%) | 96% | 46% (27% to 66%) | 21% (4% to 41%) | 8% (1% to 16%) |
| rand3 | 210 (42 vol) | cautious (target 5%) | 80% | 24% (14% to 37%) | 10% (3% to 19%) | 1% (0% to 2%) |
| rand3 | 210 (42 vol) | balanced (target 10%) | 80% | 24% (14% to 37%) | 10% (3% to 19%) | 1% (0% to 2%) |
| rand3 | 210 (42 vol) | lenient (target 20%) | 80% | 24% (14% to 37%) | 10% (3% to 19%) | 1% (0% to 2%) |
| fam3 | 42 (42 vol) | cautious (target 5%) | 100% | 21% (10% to 33%) | 7% (0% to 17%) | 0% (0% to 0%) |
| fam3 | 42 (42 vol) | balanced (target 10%) | 100% | 21% (10% to 33%) | 7% (0% to 17%) | 0% (0% to 0%) |
| fam3 | 42 (42 vol) | lenient (target 20%) | 100% | 21% (10% to 33%) | 7% (0% to 17%) | 0% (0% to 0%) |
| all11 | 42 (42 vol) | cautious (target 5%) | 95% | 30% (18% to 45%) | 12% (2% to 23%) | 2% (0% to 8%) |
| all11 | 42 (42 vol) | balanced (target 10%) | 95% | 30% (18% to 45%) | 12% (2% to 23%) | 2% (0% to 8%) |
| all11 | 42 (42 vol) | lenient (target 20%) | 95% | 30% (18% to 45%) | 12% (2% to 23%) | 2% (0% to 8%) |
| g2o1 | 126 (42 vol) | cautious (target 5%) | 41% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| g2o1 | 126 (42 vol) | balanced (target 10%) | 41% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| g2o1 | 126 (42 vol) | lenient (target 20%) | 41% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |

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

## placenta: 16 volumes (loop + sealed; one and two masks on sealed only); bad line (E12) = vote Dice below 0.832

| configuration | draws | mode | accepted | bad among accepted, E12 line | below 0.75 | below 0.70 |
|---|---|---|---|---|---|---|
| one | 55 (5 vol) | cautious (target 5%) | 85% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| one | 55 (5 vol) | balanced (target 10%) | 85% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| one | 55 (5 vol) | lenient (target 20%) | 87% | 2% (0% to 8%) | 0% (0% to 0%) | 0% (0% to 0%) |
| two | 25 (5 vol) | cautious (target 5%) | 100% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| two | 25 (5 vol) | balanced (target 10%) | 100% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| two | 25 (5 vol) | lenient (target 20%) | 100% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| rand3 | 80 (16 vol) | cautious (target 5%) | 81% | 1% (0% to 4%) | 0% (0% to 0%) | 0% (0% to 0%) |
| rand3 | 80 (16 vol) | balanced (target 10%) | 81% | 1% (0% to 4%) | 0% (0% to 0%) | 0% (0% to 0%) |
| rand3 | 80 (16 vol) | lenient (target 20%) | 81% | 1% (0% to 4%) | 0% (0% to 0%) | 0% (0% to 0%) |
| fam3 | 16 (16 vol) | cautious (target 5%) | 94% | 7% (0% to 20%) | 0% (0% to 0%) | 0% (0% to 0%) |
| fam3 | 16 (16 vol) | balanced (target 10%) | 94% | 7% (0% to 20%) | 0% (0% to 0%) | 0% (0% to 0%) |
| fam3 | 16 (16 vol) | lenient (target 20%) | 94% | 7% (0% to 20%) | 0% (0% to 0%) | 0% (0% to 0%) |
| all11 | 16 (16 vol) | cautious (target 5%) | 94% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| all11 | 16 (16 vol) | balanced (target 10%) | 94% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| all11 | 16 (16 vol) | lenient (target 20%) | 94% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| g2o1 | 48 (16 vol) | cautious (target 5%) | 50% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| g2o1 | 48 (16 vol) | balanced (target 10%) | 50% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |
| g2o1 | 48 (16 vol) | lenient (target 20%) | 50% | 0% (0% to 0%) | 0% (0% to 0%) | 0% (0% to 0%) |

One mask, by recipe (balanced): accepted share and mean vote Dice of the accepted / rejected

| recipe | accepted | Dice accepted | Dice not accepted |
|---|---|---|---|
| u2d_3dir | 100% | 0.949 | nan |
| u2d_lowres | 0% | nan | 0.576 |
| u2d_s0 | 100% | 0.946 | nan |
| u2d_s1 | 100% | 0.942 | nan |
| u2d_s2 | 100% | 0.943 | nan |
| u2d_short | 100% | 0.937 | nan |
| u2d_small | 100% | 0.939 | nan |
| u3d_few | 100% | 0.937 | nan |
| u3d_long | 80% | 0.964 | 0.798 |
| u3d_s0 | 80% | 0.958 | 0.572 |
| u3d_s1 | 80% | 0.956 | 0.576 |

10 worst accepted (balanced):

- WL018 rand3 top u2d_s0: vote Dice 0.824
- WL018 fam3 top u2d_s0: vote Dice 0.824
- WL020 rand3 top u2d_short: vote Dice 0.854
- WL020 rand3 top u2d_short: vote Dice 0.854
- WL020 rand3 top u2d_s2: vote Dice 0.864
- WL020 fam3 top u2d_s2: vote Dice 0.864
- WL004 fam3 top u2d_s0: vote Dice 0.865
- WL004 all11 top u2d_s0: vote Dice 0.865
- WL004 g2o1 top u2d_s0: vote Dice 0.865
- WL004 rand3 top u2d_s0: vote Dice 0.865

Labelled volumes (2), real labels, nothing chosen from them:

- all11: 2 draws, balanced accepts 100%; accepted top real Dice min 0.937, median 0.941; not accepted median nan
- fam3: 2 draws, balanced accepts 100%; accepted top real Dice min 0.922, median 0.923; not accepted median nan
- g2o1: 6 draws, balanced accepts 33%; accepted top real Dice min 0.888, median 0.888; not accepted median 0.854
- one: 22 draws, balanced accepts 86%; accepted top real Dice min 0.827, median 0.919; not accepted median 0.576
- rand3: 10 draws, balanced accepts 80%; accepted top real Dice min 0.910, median 0.922; not accepted median 0.834
- two: 10 draws, balanced accepts 100%; accepted top real Dice min 0.910, median 0.922; not accepted median nan
