# Does an exact copy of a mask lift it to first in judge v6's vesicle order?

- **Added:** 2026-12-16, Will (day run)
- **Why it matters:** a lab may send the same mask twice or two near-identical models; if v6's STAPLE/median lifts a copied bad mask to first, the app should judge exact copies once (E40 found this helps placenta)
- **How:** workspaces/will/dayrun/e47/copies.py: 47 vesicle volumes, each given mask copied once or twice into the 8; rank of the copied mask and first place, STAPLE vs median; own model masks too
- **Time:** 15 min
- **Needs:** workstation (day run)
- **Owner:** Will (day run)
- **Source:** none
- **Result:** 2026-12-16. Yes: under STAPLE one copy of a bad vesicle mask puts it first in 18% of cases, two in 49% (median overlap: 0%); v6 should judge byte-identical masks once Details: `workspaces/will/dayrun/e47/report_e47.md`
