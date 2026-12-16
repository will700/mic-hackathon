# Vesicle 3D order: in 44 of 47 volumes two different masks tie on median agreement and the CSV breaks the tie by file name. Which tie-break picks the better mask: mean overlap or the reference?

- **Added:** 2026-12-16, Will (day run)
- **Why it matters:** Expert review P0: ties broken by file name in the submission CSV. One swapped pair per volume moves the scored order; a better tie-break is a free gain.
- **How:** Tied pairs from the shipped judge on all given masks (E26 cache); truth = Dice with the vote of the other given masks (fair leave-one-out, loop + sealed) and real labels on the 5 labelled volumes (once); tie-breaks: file name (now), mean pairwise Dice, reference overlap (e3sub_ens1_dice).
- **Time:** 30 min
- **Needs:** the workstation
- **Owner:** Will (day run), since 2026-12-16
- **Source:** docs/notes/2026-12-16-expert-review.md (P0)
- **Result:** 2026-12-16. No tie-break beats file name: 44 tied pairs, near-equal masks (gap 0.021); file name 62%, mean overlap 57%, reference 50% (luck); whole order 0.89 either way. Harmless; mean overlap is a content-based alternative at no cost. Details: `workspaces/will/dayrun/e39/report_e39.md`
