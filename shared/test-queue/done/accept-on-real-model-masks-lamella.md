# Does the lamella Accept of the judge the app ships hold on masks with real model mistakes?

- **Added:** 2026-12-16, Will
- **Why it matters:** Same reason as for 3D: the lamella Accept was calibrated on the 3 given models only.
- **How:** The judge, unchanged, on our 8 lamella model masks per dev image, truth = the corrected mask. Code: workspaces/will/dayrun/e23/.
- **Time:** 1 hour
- **Needs:** the workstation
- **Owner:** nobody yet
- **Source:** docs/notes/2026-12-16-day-run-ml-checks.md
- **Result:** 2026-12-16. It is cautious, but the 10% promise does not carry to worse models. With 3 of our own lamella model masks it accepts 11% of draws (given models: 62%), and 45% of the accepted tops (19 to 72%, 7 sequences) are below the strict line of 99.57% pixels right; none is below 99% right (0 of 44). One or two masks: always Review. For a lab's own models the promise should read 'rarely accepts; never a mask below 99% right'. Details: `workspaces/will/dayrun/e23/report_e23.md`
