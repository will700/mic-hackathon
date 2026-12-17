# Judges v5, v6 and v6.1 of the app, measured by the app's own agent

_17 Dec 2026, Yoel's agent I. Status: history. Judge v7 is in the app since 17 Dec: v6.1 without its model files, plus what passed in Night 2. On full sets of masks its numbers are those of v6.1 below._

v6 is level with or better than v5 on every full set of masks, except that it asks a person about more volumes. v6.1 is level with v6 there, and better on placenta.

- **Full sets of masks (three model masks per lamella image, all masks of a volume):** the numbers are on the cards, `shared/app/mask_inbox/judge/*/card.json`. `uv run shared/app/judge_numbers.py compare v5 v6` prints them.
- **v6.1 against v6 on full sets:** lamella and vesicles the same; placenta order 0.938 to 0.957, accepted 16 to 17 of 20 volumes, 17.7 to 12.5 s for a volume.
- **One and two lamella masks** (132 dev images, `few_masks.py`): one mask finds the worst quarter at 0.739 (v5) and 0.896 (v6, v6.1), where 0.5 is luck; two masks are in the right order in 54.8% and 80.1%.
- **The same images as "another object":** two masks 71.5% (v5) and 79.5% (v6), but one mask 0.844 (v5) and **0.756 (v6): worse**. So v6 compares masks of one image better, and masks of different images less well. For such an object a person
  decides about every image, so only the order of the waiting list suffers. **The cause, measured check by check (`few/lamella.json`):** the check of loose pieces alone finds the worst quarter at 0.846 in both judges. The check of the edges is capped in v5 and says nothing (0.517 across images, 51.1% of pairs).
  Without the cap, in v6, it puts 78.3% of pairs right but says little across images (0.603), as it follows the contrast of each image. We thought that loose pieces alone would do better for one mask. **That does not hold** on other data (mitochondria, placenta, synapses; 17 Dec, `shared/night2/out_check_other_loose_pieces.md`), so nothing was changed.
- **Three to five masks of a volume:** not settled here. Two of seven volumes were run (`few/`), and v6 and v6.1 gave the same first mask and the same verdicts. Each volume takes about 20 minutes on a laptop, so we stopped. Use Will's larger run instead:
  `workspaces/will/dayrun/e53/report_e53.md` (v6.1 is much better with five vesicle masks; three placenta masks are the open point).
- **Masks from our own models** (`own_models.py`, on Will's workstation): lamella is done, `shared/night2/out_v6_own_models_lamella_partial.md`. v6 and the old judge are level: with three of our own masks, Balanced accepts 11% and about half of those are bad.
  Vesicles and placenta ran out of memory with 8 workers. They wait for Will's yes to a smaller run (`shared/compute/requests/yoel-v6-own-models-volumes.req`).
