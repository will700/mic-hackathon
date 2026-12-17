# Judges v5, v6 and v6.1 of the app, measured by the app's own agent

_17 Dec 2026, Yoel's agent I. Status: v6 is the default of the app; v6.1 (`judge_v6.py` of commit `113ece8b`) waits for Yoel's yes to an exact copy in the repository._

v6 is level with or better than v5 on every full set of masks, except that it asks a person about more volumes. v6.1 is level with v6 there, and better on placenta.

- **Full sets of masks (three model masks per lamella image, all masks of a volume):** the numbers are on the cards, `shared/app/mask_inbox/judge/*/card.json`. `uv run shared/app/judge_numbers.py compare v5 v6` prints them.
- **v6.1 against v6 on full sets:** lamella and vesicles the same; placenta order 0.938 to 0.957, accepted 16 to 17 of 20 volumes, 17.7 to 12.5 s for a volume.
- **One and two lamella masks** (132 dev images, `few_masks.py`): one mask finds the worst quarter at 0.739 (v5) and 0.896 (v6, v6.1), where 0.5 is luck; two masks are in the right order in 54.8% and 80.1%.
- **The same images as "another object":** two masks 71.5% (v5) and 79.5% (v6), but one mask 0.844 (v5) and **0.756 (v6): worse**. So v6 compares masks of one image better, and masks of different images less well. For such an object a person
  decides about every image, so only the order of the waiting list suffers. Likely cause, from the code and not proved yet: v5 caps the check of the edges and most lamella masks reach the cap, so loose pieces decide; v6 took the cap away, so the contrast of each image counts too.
- **Three to five masks of a volume:** not settled here. Two of seven volumes were run (`few/`), and v6 and v6.1 gave the same first mask and the same verdicts. Each volume takes about 20 minutes on a laptop, so we stopped. Use Will's larger run instead:
  `workspaces/will/dayrun/e53/report_e53.md` (v6.1 is much better with five vesicle masks; three placenta masks are the open point).
- **Masks from our own models:** `own_models.py`, waits for Will's yes (`shared/compute/requests/yoel-v6-own-models.req`).
