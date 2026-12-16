# Does the shipped judge's first mask stay close to the best one on real model masks (not only on given masks)?

- **Added:** 2026-12-16, Will (day run)
- **Why it matters:** Accept failed to carry to model masks (E22); if the order carries, the write-up can say 'the order holds, the promise needs your own limits'; if not, the order claim is given-masks only too.
- **How:** From the E22 and E23b caches: truth lost by the first mask against the best (vote Dice for 3D, share of pixels right for lamella), against a random pick, for 3 random, 3 of one family, all, 2 given + 1 own.
- **Time:** 20 min
- **Needs:** nothing
- **Owner:** Will (day run), since 2026-12-16
- **Source:** workspaces/will/dayrun/e22/report_e22.md
- **Result:** 2026-12-16. 3D order carries to real model masks (first mask loses 0.00-0.03 Dice vs 0.03-0.11 random); lamella fine with given masks in the pool, weak with model-only pools (all 8: 2.1% of pixels lost vs 2.6% random). Details: `workspaces/will/dayrun/e33/report_e33.md`
