# E29: border roughness alone and fuzzy areas (given 3D masks, loop + sealed, truth = vote)

## placenta: 16 volumes, 160 masks

- 1 fuzzy patch: the fuzzy copy is rougher in 100% of masks; roughness up 0.1% (median), true Dice down 0.0000
- 3 fuzzy patches: the fuzzy copy is rougher in 100% of masks; roughness up 0.3% (median), true Dice down 0.0001
- roughness alone on the given masks (smoother = better): spot 0.69 (0.62 to 0.77), order 0.39
- given masks: rougher than the median of their volume's masks and in the worst quarter: 27 of 40 bad

## vesicle: 42 volumes, 336 masks

- 1 fuzzy patch: the fuzzy copy is rougher in 100% of masks; roughness up 0.6% (median), true Dice down 0.0016
- 3 fuzzy patches: the fuzzy copy is rougher in 100% of masks; roughness up 1.8% (median), true Dice down 0.0044
- roughness alone on the given masks (smoother = better): spot 0.46 (0.41 to 0.51), order -0.35
- given masks: rougher than the median of their volume's masks and in the worst quarter: 30 of 84 bad
