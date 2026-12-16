# Is judge v6's 16-bit lamella gain (24% to 70%) robust to its erode_r setting?

- **Added:** 2026-12-16, Will (day run)
- **Why it matters:** judge v6 claims 16-bit lamella corrected-first rises from 24% to 70% per sequence with erode_r=3, a setting chosen on the same 6 sequences; E21 found nothing above luck in folds. If only r=3 works, the 70% should not be quoted as a property of the method.
- **How:** workspaces/will/dayrun/e49/erode_sweep.py: judge_v6 unchanged except erode_r forced 0..5, all 132 dev images, per image and per sequence with intervals
- **Time:** 20 min
- **Needs:** workstation (day run)
- **Owner:** Will (day run)
- **Source:** none
- **Result:** 2026-12-16. Robust to erode_r (63-68% per image for every r from 1 to 5; r=0 42%), but only 6 sequences: 70% per sequence, interval 37-98% Details: `workspaces/will/dayrun/e49/report_e49.md`
