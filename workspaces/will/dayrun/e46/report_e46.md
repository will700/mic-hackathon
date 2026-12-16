# E46: judge v6's Accept with 3 to 5 given 3D masks, with v6's order and with Fred's average of ranks

Bad line (25% quantile): given vesicle 0.796, placenta 0.837; labelled (real Dice) vesicle 0.810, placenta 0.846.
Accepted = share of draws where the top mask is accepted; bad among accepted with a 95% interval from redrawing volumes. Placenta v6 = the version before 19:02 (image-coupled vote at every size).

| object | masks | rule | draws | accepted | bad among accepted | top mask is bad (all draws) |
|---|---|---|---|---|---|---|
| placenta (given) | 3 | average of ranks (Fred) | 128 | 64% | 1.2% (0.0% to 3.8%) | 6% |
| placenta (given) | 3 | reference | 128 | 52% | 0.0% (0.0% to 0.0%) | 9% |
| placenta (given) | 3 | v6 as it is | 128 | 59% | 1.3% (0.0% to 4.6%) | 7% |
| placenta (given) | 4 | average of ranks (Fred) | 128 | 74% | 0.0% (0.0% to 0.0%) | 2% |
| placenta (given) | 4 | reference | 128 | 65% | 0.0% (0.0% to 0.0%) | 8% |
| placenta (given) | 4 | v6 as it is | 128 | 73% | 0.0% (0.0% to 0.0%) | 5% |
| placenta (given) | 5 | average of ranks (Fred) | 128 | 77% | 1.0% (0.0% to 3.5%) | 5% |
| placenta (given) | 5 | reference | 128 | 71% | 1.1% (0.0% to 3.8%) | 7% |
| placenta (given) | 5 | v6 as it is | 128 | 74% | 1.1% (0.0% to 3.7%) | 5% |
| placenta (labelled) | 3 | average of ranks (Fred) | 16 | 69% | 0.0% (0.0% to 0.0%) | 0% |
| placenta (labelled) | 3 | reference | 16 | 69% | 0.0% (0.0% to 0.0%) | 0% |
| placenta (labelled) | 3 | v6 as it is | 16 | 75% | 0.0% (0.0% to 0.0%) | 6% |
| placenta (labelled) | 4 | average of ranks (Fred) | 16 | 88% | 0.0% (0.0% to 0.0%) | 0% |
| placenta (labelled) | 4 | reference | 16 | 88% | 0.0% (0.0% to 0.0%) | 0% |
| placenta (labelled) | 4 | v6 as it is | 16 | 88% | 0.0% (0.0% to 0.0%) | 0% |
| placenta (labelled) | 5 | average of ranks (Fred) | 16 | 94% | 0.0% (0.0% to 0.0%) | 0% |
| placenta (labelled) | 5 | reference | 16 | 88% | 0.0% (0.0% to 0.0%) | 0% |
| placenta (labelled) | 5 | v6 as it is | 16 | 94% | 0.0% (0.0% to 0.0%) | 0% |
| vesicle (given) | 3 | average of ranks (Fred) | 336 | 48% | 0.0% (0.0% to 0.0%) | 3% |
| vesicle (given) | 3 | reference | 336 | 39% | 0.0% (0.0% to 0.0%) | 4% |
| vesicle (given) | 3 | v6 as it is | 336 | 50% | 0.0% (0.0% to 0.0%) | 4% |
| vesicle (given) | 4 | average of ranks (Fred) | 336 | 56% | 0.0% (0.0% to 0.0%) | 0% |
| vesicle (given) | 4 | reference | 336 | 45% | 0.0% (0.0% to 0.0%) | 1% |
| vesicle (given) | 4 | v6 as it is | 336 | 59% | 0.0% (0.0% to 0.0%) | 0% |
| vesicle (given) | 5 | average of ranks (Fred) | 336 | 58% | 0.0% (0.0% to 0.0%) | 0% |
| vesicle (given) | 5 | reference | 336 | 43% | 0.0% (0.0% to 0.0%) | 0% |
| vesicle (given) | 5 | v6 as it is | 336 | 40% | 0.0% (0.0% to 0.0%) | 38% |
| vesicle (labelled) | 3 | average of ranks (Fred) | 40 | 42% | 0.0% (0.0% to 0.0%) | 10% |
| vesicle (labelled) | 3 | reference | 40 | 35% | 0.0% (0.0% to 0.0%) | 10% |
| vesicle (labelled) | 3 | v6 as it is | 40 | 42% | 0.0% (0.0% to 0.0%) | 5% |
| vesicle (labelled) | 4 | average of ranks (Fred) | 40 | 42% | 0.0% (0.0% to 0.0%) | 0% |
| vesicle (labelled) | 4 | reference | 40 | 28% | 0.0% (0.0% to 0.0%) | 10% |
| vesicle (labelled) | 4 | v6 as it is | 40 | 50% | 0.0% (0.0% to 0.0%) | 0% |
| vesicle (labelled) | 5 | average of ranks (Fred) | 40 | 55% | 0.0% (0.0% to 0.0%) | 0% |
| vesicle (labelled) | 5 | reference | 40 | 45% | 0.0% (0.0% to 0.0%) | 0% |
| vesicle (labelled) | 5 | v6 as it is | 40 | 35% | 0.0% (0.0% to 0.0%) | 22% |