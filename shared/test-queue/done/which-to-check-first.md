# Which vesicle volumes should a lab check first: the worst, random ones, or those in the middle?

- **Added:** 2026-12-16, Yoel
- **Why it matters:** Decides what the app asks about first when a lab brings a new model. If the middle or random wins early, the first five checks change; if not, the order stays as it is.
- **How:** lab_calib_models.py (E32b) with the checked volumes chosen in three orders instead of at random only: lowest score first, random, and next to the point halfway between good and bad answers so far (function play in workspaces/yoel/lab-learns/learns.py). k = 3, 5, 10; answers wrong 0, 10, 20%. Report accepted share of the whole list and bad among those.
- **Time:** 30 min
- **Needs:** the workstation (reference scores)
- **Owner:** Will (day run), since 2026-12-16
- **Source:** workspaces/yoel/lab-learns/README.md
- **Result:** 2026-12-16. Middle: vesicles n=5, 43% accepted / 0% bad (random 48% / 3.4%); with 20% wrong answers 40% / 0% (random 26% / 6%). Worst first never sets a usable limit. Placenta: random accepts more (50-56% vs 25-38%), both ~0% bad. Details: `workspaces/will/dayrun/e32/report_e32c.md`
