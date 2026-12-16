# Is the gain of Fred's 'lamella in one piece first' over image fit real?

- **Added:** 2026-12-16, Will
- **Why it matters:** Finding the corrected lamella mask is the organisers' question and our weakest number. If the gain holds over seeds, the rule can go into the judge for first place; if not, leave image fit alone.
- **How:** Fred's rule (0.1% tolerance), then energy_l1, over 20 image-fit seeds and 20 fold splits of sequences, per sequence with an interval. Code: workspaces/will/dayrun/e24/.
- **Time:** 45 min
- **Needs:** the workstation
- **Owner:** nobody yet
- **Source:** docs/notes/2026-12-15-fred-smallest-set-and-standalone.md
- **Result:** 2026-12-16. Yes, a safe small gain. Per sequence 55.5% against 50.0% for image fit alone: +5.6 points (+0.4 to +12.7), +5.1 to +6.2 at every one of 20 seeds; per image 66.3% against 59.7%. It never breaks an image. Only 3 to 5 sequences gain, so few independent cases. Whether it goes into the judge is Fred's and the judge owner's call. Details: `workspaces/will/dayrun/e24/report_e24.md`
