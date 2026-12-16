# How many checked volumes does a lab need to set its own one-mask Accept limit for vesicles?

- **Added:** 2026-12-16, Will (day run)
- **Why it matters:** E22: limits set on the given masks fail on real model output (48% bad). If a few checked volumes of the lab's own masks give a limit that holds, the app can say 'check N volumes to switch Accept on'; if not, vesicle Accept stays off.
- **How:** Our 11 models' vesicle masks as a lab's output, score = Dice with the cross-half reference (e3sub_ens1_dice), truth = vote; draw k = 1, 2, 3, 5, 10 calibration volumes 200 times, set the cut for 10% bad on them, measure accepted and bad on the other volumes.
- **Time:** 30 min
- **Needs:** nothing
- **Owner:** Will (day run), since 2026-12-16
- **Source:** workspaces/will/dayrun/e22/report_e22_fix.md
