# With 2 to 5 given 3D masks, does each mask's own score (reference) or the average of ranks beat agreement, scored against the vote of the masks left out?

- **Added:** 2026-12-16, Will (day run)
- **Why it matters:** Fred (17:05) found on the 7 labelled volumes that agreement collapses with 2-3 masks while the reference holds; the shipped judge orders 3+ masks by agreement. If it holds on 58 more volumes, the judge should order small sets by the reference or the average of ranks.
- **How:** Loop + sealed volumes (42 vesicle, 16 placenta). Subsets of k = 2, 3, 4, 5 given masks (up to 30 per k per volume); truth = Dice with the majority of the given masks NOT in the subset; rank by agreement (median Dice inside the subset), by the cross-half reference (e3sub_ens1_dice), and by the average of the two ranks. Report order (Spearman) and best-picked, per volume.
- **Time:** 45 min
- **Needs:** the workstation
- **Owner:** Will (day run), since 2026-12-16
- **Source:** workspaces/fred/fewer-masks/; docs/notes/2026-12-16-fred-lamella-failures.md (Proposal)
- **Result:** 2026-12-16. Yes: on 58 volumes against a leave-out vote, the reference orders 3-5 given masks better than agreement (vesicles 3 masks 0.55 vs 0.38; 5 masks first best 40% vs 22%; placenta 3 masks 0.61 vs 0.46). New function judge_with_reference_accept_small. Details: `workspaces/will/dayrun/e36/report_e36.md`
