# Does the Accept of the judge the app ships hold on 3D masks with real model mistakes?

- **Added:** 2026-12-16, Will
- **Why it matters:** The app ships judge_with_reference_accept as it is. Its 3D Accept limits were set and tested only on the given masks, which are copies of the answer with planted damage; a lab brings real model output. If the bad share among accepted masks stays at the target, say so. If not, raise the floors or send those cases to Review before the app relies on them, and tell Yoel.
- **How:** The judge, unchanged, on the masks of our 11 trained models per volume (data/_work/overnight/t1/), vesicles and placenta: one mask, two, three at random, three of one family (shared mistakes), all 11, and 2 given + 1 own. Share accepted and share of accepted masks that are bad; truth = vote of the given masks, real labels on the 7 labelled volumes apart, once. Code: workspaces/will/dayrun/e22/.
- **Time:** 1.5 hours
- **Needs:** the workstation
- **Owner:** Will (day run), since 2026-12-16
- **Source:** docs/notes/2026-12-16-day-run-ml-checks.md; workspaces/will/pick-best/README.md (the reference is no better than the masks it grades)
- **Result:** 2026-12-16. Vesicle Accept breaks on our own models' masks (one mask: 83% accepted, 39% bad with the fair leave-one-out line after the audit [first reported 48%], target 10%; 3+: 72%, 16%); no stricter cut fixes it without accepting no given mask; placenta holds (0-7% bad). Proposal: judge_with_reference_accept_safe (vesicles always Review). Details: `workspaces/will/dayrun/e22/report_e22.md`
