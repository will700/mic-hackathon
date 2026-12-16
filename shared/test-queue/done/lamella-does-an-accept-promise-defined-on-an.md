# Lamella: does an Accept promise defined on an absolute line (99% of pixels right) carry from the given masks to model output?

- **Added:** 2026-12-16, Will (day run)
- **Why it matters:** E23: the strict relative line (99.56%) breaks on model output, yet no accepted mask was below 99% right. If an absolute line carries, the app can promise 'at most 10% of accepted masks below 99% right' for any lab.
- **How:** From the E23b cache (shipped judge): score = the first mask's calibrated quality; cut chosen on the 3 given model masks in 5 sequence folds for at most 10% / 5% below 99% (and 99.5%); applied to pools of our models' masks; accepted and bad per sequence.
- **Time:** 20 min
- **Needs:** nothing
- **Owner:** nobody yet
- **Source:** workspaces/will/dayrun/e23/report_e23b.md
- **Result:** 2026-12-16. No: a cut set on the given masks for an absolute line (99% or 99.5% right) accepts our models' masks with 26-68% below the line. A lab needs limits set on its own checked images (E32). Details: `workspaces/will/dayrun/e35/report_e35.md`
