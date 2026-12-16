# E37: energy_l1 with and without wrap-around borders (132 dev images, 20 seeds; luck 25%)

Wrap-around border pixels per mask: median 17, max 528 (of about 400,000 pixels).

| rule | per image (mean over seeds) | per sequence | images changed (per seed, mean) | fix minus shipped, per sequence |
|---|---|---|---|---|
| energy_l1 alone, wrap (as shipped) | 59.7% | 50.0% | | |
| energy_l1 alone, interior only | 59.7% | 50.0% | 0.1 | +0.0% (+0.0% to +0.0%) |
| one piece, then energy_l1 (shipped), wrap (as shipped) | 66.3% | 55.5% | | |
| one piece, then energy_l1 (shipped), interior only | 66.4% | 55.5% | 0.1 | +0.0% (+0.0% to +0.0%) |