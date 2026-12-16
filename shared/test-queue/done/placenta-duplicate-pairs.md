# Placenta: does agreement get worse with more masks because near-duplicate pairs vouch for each other?

- **Added:** 2026-12-16, Will
- **Why it matters:** Marked 'not tested' on 15 Dec. If true, counting each near-duplicate pair once could steady the placenta order. The '3 or more of the others' rule already picks the best mask in both labelled volumes, so the gain is likely small.
- **How:** Group the 10 placenta masks by pairwise Dice, keep one per group, rerun agreement. Vote on the 18 unlabelled volumes first, the 2 labelled ones once.
- **Time:** 45 min
- **Needs:** nothing
- **Owner:** Will (day run), since 2026-12-16
- **Source:** `docs/notes/2026-12-15-3d-agreement-as-stand-in.md`
- **Result:** 2026-12-16. No: only 6 of 18 volumes have near-duplicates; deduplicating changes the vote order by -0.02 to +0.03 and lowers it on real labels (0.57 to 0.40). Keep agreement as it is. Details: `workspaces/will/dayrun/e28/report_e28.md`
