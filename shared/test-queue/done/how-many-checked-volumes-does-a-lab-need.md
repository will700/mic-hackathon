# How many checked volumes does a lab need to set its own one-mask Accept limit for vesicles?

- **Added:** 2026-12-16, Will (day run)
- **Why it matters:** E22: limits set on the given masks fail on real model output (39% bad with the fair line; first reported 48%). If a few checked volumes of the lab's own masks give a limit that holds, the app can say 'check N volumes to switch Accept on'; if not, vesicle Accept stays off.
- **How:** Our 11 models' vesicle masks as a lab's output, score = Dice with the cross-half reference (e3sub_ens1_dice), truth = vote; draw k = 1, 2, 3, 5, 10 calibration volumes 200 times, set the cut for 10% bad on them, measure accepted and bad on the other volumes.
- **Time:** 30 min
- **Needs:** nothing
- **Owner:** Will (day run), since 2026-12-16
- **Source:** workspaces/will/dayrun/e22/report_e22_fix.md
- **Result:** 2026-12-16. Roughly, not a guarantee. With the fair line (after the audit): one model's vesicle masks, 5 checked volumes: median 43% accepted, 0% bad, 8% of labs above 10% (first reported 32%, 7%, 13%); 11 mixed models need ~10 volumes and a stricter cut (median 6% bad, 24% of labs above 10%). Placenta: 3 volumes enough (0% bad). Details: `workspaces/will/dayrun/e32/report_e32.md`
