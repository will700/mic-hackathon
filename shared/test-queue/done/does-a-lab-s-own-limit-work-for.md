# Does a lab's own limit work for each of our eleven models, when a person only says good or not good?

- **Added:** 2026-12-16, Yoel
- **Why it matters:** If yes, the app can learn a lab's Accept limit from its first checked volumes, and the write-up can say that checking buys less checking later. If no, the app keeps fixed limits and the warning in its docs.
- **How:** Extend workspaces/will/dayrun/e32/lab_calib.py, vesicles and placenta: (1) each of the 11 models alone, not only u3d_s0; (2) the checked volumes give only good or not good, with 0, 10 and 20% of the answers wrong; (3) compare with the shipped limit and with accepting everything. Report share accepted and share bad together, the spread over draws, and for how many models it ends above 10% bad.
- **Time:** 1 to 2 hours
- **Needs:** the workstation (the masks of our own models are there)
- **Owner:** Will (day run), since 2026-12-16
- **Source:** docs/notes/2026-12-16-learnings-from-the-vesicle-accept.md
- **Result:** 2026-12-16. Yes for most models: one model, 3-5 checked volumes, good/not-good answers: vesicles median lab under 10% bad for 11 of 11 models (accepting 46-54% vs the shipped limit's 88-100% with 19-43% bad); 20% wrong answers lower accepts to 32-36% and push 2 bad models above 10%; placenta 69% accepted, 0% bad. Details: `workspaces/will/dayrun/e32/report_e32b.md`
