# Does Fred's faint-border weighting improve Judge v6 on 4-mask lamella?

- **Added:** 2026-12-16, Fred
- **Why it matters:** Fred's faint-border weighting (weights_test.py, all by seen) was an unproven candidate on Judge v5 (+1.5 pts on look) and has never been tested on Judge v6; test on Fred's 65-image look half first, and only if it clearly improves v6 on look (e.g. fixes 8-bit without hurting 16-bit), confirm once on the 67-image check half before adding to judge_v6 (otherwise drop).
- **How:** Apply the edge-visibility pixel weight from workspaces/fred/failures/lines/weights_test.py (all by seen) to disputed pixels in judge_v6._energy_v6 on Fred's look half (workspaces/fred/failures/split.csv, n=65, 21 seqs; never touch the 37 holdout images); report Top-1 per image and per sequence (8-bit and 16-bit) vs Judge v6.
- **Time:** 10 min
- **Needs:** CPU (Will day run or Yoel)
- **Owner:** Will (day run), since 2026-12-16
- **Source:** workspaces/fred/failures/lines/weights_test.py; docs/notes/2026-12-16-fred-lamella-failures.md
- **Dropped:** 2026-12-16. Hurts on v6 (look half: 67.7% -> 55.4% per image, 60.9% -> 50.8% per sequence; 2 fixed, 10 broken). Check half not used. workspaces/will/dayrun/e43/report_e43_look.md
