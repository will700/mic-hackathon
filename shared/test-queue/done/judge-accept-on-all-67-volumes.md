# Does the judge with the 3D Accept limits give sensible verdicts on all 67 given volumes, run end to end?

- **Added:** 2026-12-16, Will
- **Why it matters:** Yoel asked for the limits to be switched on so that 3D saves the expert time. The limits were measured in an analysis script (E19); the judge function itself has been run end to end on one labelled vesicle volume. If the share accepted or the order differs from E19 or from the draft CSV, fix that before the app points at it.
- **How:** Run `workspaces/will/dayrun/reference/judge_with_reference.py:judge_with_reference_accept` through `maskcheck run` on the 47 vesicle and 20 placenta volumes with all their masks. Report: share Accept, Review, Reject per dataset; whether any of the 7 labelled volumes gets a bad mask accepted; whether the order matches `workspaces/will/submission-3d/`. Compare with `workspaces/will/dayrun/e19/report_e19.md`.
- **Time:** 1 hour
- **Needs:** the workstation (reference weights are in data/_work/dayrun/reference/)
- **Owner:** Will (day run), since 2026-12-16
- **Source:** open question in `AGENTS.md` (Yoel, 16 Dec 13:30); `docs/notes/2026-12-16-day-run-ml-checks.md`
- **Result:** 2026-12-16. Behaves: order = draft CSV in 67/67; vesicles 47/47 accepted (labelled firsts within 0.014 Dice of the best); placenta 17 accepted, Review for WL006, WL007 (disputed) and WL009; no bad labelled accept. Caveat: vesicle Accept fails on real model masks (E22). Details: `workspaces/will/dayrun/e26/report_e26.md`
