# Proposed changes to the overnight plan

_2026-12-15 evening, Yoel with Claude. For Will, Fred and Giorgia. Status: **proposal, not agreed.** It comments on the
16-item draft in `workspaces/will/overnight-plan.md` (Will's file, not edited). Item numbers are Will's._

Keep the scorecard, but fix how it scores lamella, and spend the night on the 3D one-mask gap. On lamella, physics
checks already spot a bad mask from that mask alone, and a first try at the plan's top item (self-fit) is at chance.

## What has been measured since the draft

| Question in the plan | Answer on lamella dev | Source |
|---|---|---|
| Does image fit work on one mask (item 1)? | Not with brightness and contrast: 19 to 28% top-1, chance is 25% | [1] |
| Does anything work on one mask? | Yes, physics: AUROC 0.89 for the worst quarter of masks, against 0.93 for agreement | [2] |
| Does any set of 1 to 3 signals beat the best single one at finding the proofread label? | No: 48 to 61% on held-out folds, against 60.6% | [1] |
| Does any set beat agreement alone at spotting a bad mask? | Barely: 0.94 with physics, against 0.93 | [2] |

[1] "Checks before the overnight run" in `docs/notes/2026-12-15-lamella-signal-sweep.md`.
[2] `workspaces/yoel/pillar-combos/README.md`.

## Fix the scorecard first

1. **Take the proofread label out of the lamella candidates** for everything except "find the proofread label". It is
   the truth, so leaving it in inflates agreement, and a disagreement map then cannot miss an error. This affects
   items 7, 8, 9, 14, 15 and 16.
2. **Report two jobs separately:** finding the proofread label, and spotting a bad mask. Different pillars win them.
3. **Report the blind share** for each error map: errors where all candidates agree, which disagreement cannot show. On
   lamella it is 13 to 27% of a model's wrong pixels.
4. **Count each milling sequence once,** or bootstrap by sequence. Image fit drops from 58% to 49% that way.
5. **On 3D, write down the expected direction and at most three features per dataset before scoring.** With 7 labelled
   volumes, the best of 16 can win by luck.

## What to run, in order

| | Run | Decides | Will's items |
|---|---|---|---|
| A | The scorecard, fixed as above, on the saved signals | The baseline table | scorecard |
| B | **Vesicles, one mask:** membrane profile, then missed vesicles | Whether one-mask mode exists for vesicles | 2, 12, 5 |
| C | **Placenta, one mask:** voxel classifier trained on the mask's own interior, then xy against xz and yz roughness | The same for placenta | 1 (placenta), 11 |
| D | **Error maps on all three datasets:** disagreement, breaks between slices (3D), small pieces, rough border. Errors caught at 5, 10 and 20%, plus the blind share | What the review queue shows | 9, 5 |
| E | **Agreement rule shared by all three datasets:** median overlap with the others, against a vote at a fraction fixed in advance (one third) | One agreement rule or three | 7 |
| F | Case difficulty: spread between candidates, and curtaining or low contrast | Which cases go to review | 13, 14 |
| G | **Combinations, tonight:** after each new lamella feature, rerun the nested search of 1 to 3 rules and drop one pillar at a time, for both jobs | The fewest rules per pillar | "morning" section |

- **Continuity between slices** is in D because the team asked for it on the call and the rewrite dropped it. It failed at
  ranking whole masks, but nobody has tested it for marking regions.
- **Merge near-duplicates before G:** perimeter with layout, specks with pieces, and the two brightness fits.
- **Combinations on 3D:** no search. Score one fixed sum, agreement plus the one physics check chosen in advance.

## Change or drop

- **Item 1, lamella:** drop to last. Only worth another try with different features.
- **Item 7:** do not choose k on lamella. It has 3 other masks and 5 classes, placenta has 9 others and 2 classes.
- **Item 10 (reverse classification):** take reference images from other milling sequences only. The "most similar"
  images are near-identical frames, so their proofread labels almost give the answer away.
- **Item 16 (quality predictor):** train it on model masks only. Otherwise a quarter of its targets are exactly 100%.
- **Items 3, 4, 6, 8 and 15:** only if time is left. Item 3 has 19 images from a few sequences, item 6 has little
  expected from it, and 4, 8 and 15 refine lamella, which is already the best-covered dataset.

## What the 09:00 check-in should be able to fill in

| | Lamella | Vesicles | Placenta |
|---|---|---|---|
| **Several masks** | agreement + pieces | agreement | agreement, low-threshold vote |
| **One mask** | pieces + border smoothness | open (B) | open (C) |
| **Marks regions** | open (D) | open (D) | open (D) |

Each rule we keep needs a one-sentence explanation. If B and C fail, we say plainly that one-mask mode on 3D gives
flags and no score.

## Needs a person

- **Will:** agree or reject the scorecard fixes before starting the run.
- **All four:** who runs the Valency literature review that backs the chosen rules? Still no owner.
