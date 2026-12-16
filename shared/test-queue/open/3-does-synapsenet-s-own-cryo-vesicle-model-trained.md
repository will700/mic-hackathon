# Does SynapseNet's own cryo vesicle model, trained on real labels (not on our vote), make a one-mask reference that real model masks cannot fool?

- **Added:** 2026-12-16, Will (day run)
- **Why it matters:** E31: references trained on the vote share our models' bias, so the vesicle Accept cannot be made safe. A reference trained on other people's real labels might not share it; if it holds, vesicle Accept could come back.
- **How:** Install synapse-net (GitHub, computational-cell-analytics), run its cryo vesicle model on the 47 vesicle tomograms, use Dice with it as the one-mask score; repeat E22 (own model masks) and E12 (given masks).
- **Time:** 2 hours
- **Needs:** Will's yes to install synapse-net and its dependencies from GitHub (the day run's attempt was refused by the permission check)
- **Owner:** nobody yet
- **Source:** workspaces/will/dayrun/e31/report_e31.md; docs/notes/2026-12-15-targeted-literature.md section 3 (no training-data overlap)
