# Does judge_general's STAPLE (5+ masks) order better than median overlap on real labels (SynapseNet)?

- **Added:** 2026-12-16, Will (day run)
- **Why it matters:** judge_general (the app's judge for other objects) uses LOO-STAPLE from 5 binary masks; E41b found STAPLE weak on given vesicle (5) and placenta masks but strong on own model masks. If STAPLE loses to median overlap on real labels, judge_general should use median (or STAPLE only from 7).
- **How:** workspaces/will/dayrun/e44/staple_general.py: SynapseNet (55 volumes, real labels), our 11 own models' masks, 8 draws of 3-9 masks and all 11; STAPLE vs median overlap; order, best first, Dice lost
- **Time:** 20 min
- **Needs:** workstation (day run)
- **Owner:** Will (day run)
- **Source:** none
- **Result:** 2026-12-16. Keep STAPLE in judge_general: on SynapseNet real labels with real model masks it beats median overlap from 4 masks on (all 11: 0.88 vs 0.57); weak only on the given vesicle/placenta masks Details: `workspaces/will/dayrun/e44/report_e44.md`
