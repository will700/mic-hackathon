# Where the recommended judge is most wrong (16 Dec, 03:03)

_Reserve list item 4. `../design/failures.py` (output `../design/out/failures.md`): the 50 loop masks with the largest gap between the
judge's rank and the true rank, per dataset, for the recommended judge (one mask: `flat`; several masks: one agreement check)._

**Several masks, agreement:**
- **When most masks share a method, agreement punishes the odd one out even when it is right.** Placenta WL018: our three full-3D models
  are right (Dice 0.96 to 0.97 against the vote) but judged among the worst, because the 2D models around them agree with each other.
  A tool that receives masks from one family of model plus one different model will distrust the different one. Suggest: say so in the
  tool ("agreement assumes the masks were made independently").
- **Blocky masks with wrong classes inside regions slip through on lamella:** 13 of the 25 worst misses are `l_lowres` (trained and run at
  quarter resolution). Their mistakes are inside regions ('class'), where the others are unsure too.

**One mask, average of checks:**
- **The given lamella models are flagged although they are good:** 17 of the 25 worst false alarms, main mistake 'thick' (their borders sit
  a pixel or two out). The normal range is set by all masks, most of which are our models, so another drawing style looks abnormal.
  Suggest: set normal ranges per mask source when a lab has history, or from the expert's accepted masks.
- **Extra pieces go unnoticed on vesicles:** 14 of 25 misses, mostly `u3d_few` drawing rings on organelles (visual round 3). No one-mask check
  catches a plausible-looking ring in the wrong place.

**Tried and dropped (16 Dec, 04:26): agreement that lets near-copies vote once** (masks linked at Dice 0.9 or 0.95, each mask scored only
against the other clusters; idea 5 of `docs/notes/2026-12-15-label-free-evaluation-techniques.md`). It spots bad masks worse everywhere
(placenta 0.81 against 0.99, vesicles 0.94 against 0.96) and picks better only on vesicles. Plain agreement stays; the tool should warn
instead (`../clustered_agree.py`).

**Tried and dropped (16 Dec, 04:33): normal ranges per mask source** (each one-mask check scaled by the same model's values on other
folds), to stop flagging a good model with an unusual drawing style. Much worse (spot with one mask: lamella 0.75 against 0.89, vesicles 0.63
against 0.83): judging a model only against itself hides that the whole model is bad. Keep shared ranges; a lab's history with one model
needs the expert's accepted masks, not the model's own (`../design/per_source.py`).
