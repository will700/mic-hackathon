# E24: Fred's 'lamella in one piece, then energy_l1', over 20 seeds and 20 fold splits (132 dev images, 42 sequences; luck 25%)

| method | per image: mean over seeds (min to max) | per sequence: mean (min to max) |
|---|---|---|
| energy_l1 alone | 59.7% (58.3% to 61.4%) | 50.0% (48.9% to 50.9%) |
| one piece (limit 0.001) then energy_l1 | 66.3% (65.2% to 67.4%) | 55.5% (54.6% to 56.9%) |
| one piece, limit chosen in folds (fair test) | 66.3% (65.2% to 67.4%) | 55.5% (54.6% to 56.9%) |

- Gain of the fixed rule per sequence, averaged over seeds: +5.6% (95% over redrawn sequences +0.4% to +12.7%); per seed from +5.1% to +6.2%.
- Images fixed / broken by the fixed rule, per seed: 8 to 10 fixed, 0 to 0 broken; sequences better / worse: 3 to 5 / 0 to 0.
- Fair test gain per sequence: +5.6% (+0.4% to +12.7%); limits chosen: 0: 0, 0.001: 100, 0.01: 0, 0.05: 0, inf: 0
- Proofread masks that break the 0.001 rule: 2%; given model masks: 13%.
- Which sequences gain (fixed rule, mean over seeds): c23 +2%, c02 +14%, c10 +16%, c45 +100%, c08 +100%