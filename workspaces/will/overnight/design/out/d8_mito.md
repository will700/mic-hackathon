### D8: recipe chosen on the other two datasets, against the target's own (cross-validated) recipe

| setting   | job   | target   | recipe_from_others                 |   from_others |   own_recipe |
|:----------|:------|:---------|:-----------------------------------|--------------:|-------------:|
| zero      | spot  | lamella  | shape_frag + fit_edge              |        0.9235 |       0.9199 |
| zero      | spot  | placenta | shape_frag + fit_edge              |        0.9538 |       0.9707 |
| zero      | spot  | vesicle  | shape_frag + fit_edge              |        0.8311 |       0.8478 |
| many      | spot  | lamella  | agree_vote + agree_ds              |        0.813  |       0.9049 |
| many      | spot  | placenta | shape_frag + agree_size + fit_edge |        0.9773 |       0.9934 |
| many      | spot  | vesicle  | shape_frag + fit_edge              |        0.8311 |       0.9668 |
| many      | pick  | lamella  | agree_ds + agree_fitw              |        0.0133 |       0.0006 |
| many      | pick  | placenta | shape_frag + fit_edge              |        0.0609 |       0.0634 |
| many      | pick  | vesicle  | shape_frag + fit_edge              |        0.0342 |       0.0077 |

### Outside data (mito, real labels): the recipe chosen on all three datasets, applied unchanged

| setting   | job   | recipe                             |   score | best_single_in_hindsight   |   n_masks |   n_volumes |
|:----------|:------|:-----------------------------------|--------:|:---------------------------|----------:|------------:|
| zero      | spot  | shape_frag + fit_edge              |  0.7885 | fit_fisher 0.864           |       168 |          21 |
| many      | spot  | shape_frag + fit_edge + agree_size |  0.8023 | fit_fisher 0.864           |       168 |          21 |
| many      | pick  | shape_frag + fit_edge              |  0.0782 | fit_edge 0.033             |       168 |          21 |
