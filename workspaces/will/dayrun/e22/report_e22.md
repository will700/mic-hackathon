# E22: penalise extra voxels against the reference (one given 3D mask, truth = vote)

## vesicle (42 volumes, 336 masks)

- share of masks thicker than the reference (s > 0): 38%; among bad masks 65%
- all volumes, by w: 0: order 0.725, spot 0.705, 0.01: order 0.739, spot 0.719, 0.02: order 0.755, spot 0.729, 0.05: order 0.760, spot 0.754, 0.1: order 0.677, spot 0.765, 0.2: order 0.558, spot 0.773
- chosen in folds: [0.02, 0.05, 0.05, 0.05, 0.05]; held-out order 0.753 vs w=0 0.725; difference per volume +0.028 (+0.008 to +0.050)
- held-out spot 0.747 vs 0.705

## placenta (16 volumes, 160 masks)

- share of masks thicker than the reference (s > 0): 29%; among bad masks 19%
- all volumes, by w: 0: order 0.808, spot 0.812, 0.01: order 0.806, spot 0.812, 0.02: order 0.805, spot 0.811, 0.05: order 0.794, spot 0.803, 0.1: order 0.766, spot 0.793, 0.2: order 0.588, spot 0.765
- chosen in folds: [0, 0, 0, 0.02, 0]; held-out order 0.804 vs w=0 0.808; difference per volume -0.004 (-0.011 to +0.000)
- held-out spot 0.811 vs 0.812
