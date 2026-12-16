# Which pillar spots a bad mask? (lamella dev)

_2026-12-15, Yoel with Claude. Source: `combos.py` on the 132 lamella dev images (42 clusters), reusing Will's saved
scores. Status: done; one definition of "bad" was checked against three others and the order of the rules held._

Finding the human-corrected mask and spotting a bad mask are different jobs, and different pillars win them. Physics
looks weak at the first job and is strong at the second, with only one mask.

**Setup:** only the 3 model masks are judged. The corrected mask is the truth and is never in the pool, as for a real
user. "Bad" is the worst quarter by pixel accuracy (below 99.57%). AUROC: 1 is perfect, 0.5 is chance.

| What is used | Masks needed | AUROC (95% range) |
|---|---|---|
| Agreement among the 3 models | several | 0.93 (0.87 to 0.96) |
| Agreement + physics, chosen on 4 folds, scored on the fifth | several | 0.94 (0.89 to 0.97) |
| Physics only (pieces, border smoothness, layout), chosen the same way | **one** | 0.89 (0.82 to 0.94) |
| Image fit only (evenness of grey, edges), chosen the same way | one | 0.80 (0.70 to 0.87) |
| Image fit, the version that finds the corrected mask in 58% of images | several | 0.45 (0.29 to 0.56) |
| Knowing which model made the mask (control) | | 0.60 |

- **Review queue:** checking the worst 20% of masks first catches 57% of all wrong pixels with agreement + piece
  count, 53% with pieces + smooth border (one mask), 18% at random, 60% with a perfect order. These two rules were
  picked after seeing the table, so read them as slightly optimistic.
- **Adding image fit to agreement and physics gains nothing here.** The nested search never picked it.
- **Near-duplicates (rank correlation 0.7 or more):** perimeter and layout (0.89); specks with pieces and with
  lamella pieces (0.78); the two brightness fits (0.93). Keep one of each.
- **3D spot check from Will's tables, not searched:** agreement means the same across volumes (0.91 vesicles, 0.98
  placenta, pooled). No one-mask technique gets above 0.46 there.
- **Are the pillars real groups?** `pillar_similarity.py` (added 15 Dec). Result: `docs/notes/2026-12-15-pillars-and-chains.md`.
- **Does the overnight judge work on the three given models?** `given_models_check.py` (16 Dec). Result: "Check before agreeing" in `docs/notes/2026-12-15-judge-design-decision.md`.
- **Limits:** almost all lamella masks are over 99% right, so "bad" is relative. Pieces and perimeter may partly
  measure how hard the image is.
