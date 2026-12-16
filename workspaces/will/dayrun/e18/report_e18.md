# E18: which single recipe as the reference? (order inside a volume, given masks, truth = vote)

## placenta (16 volumes)

u2d_3dir 0.83 | u2d_s1 0.81 | u3d_long 0.81 | u2d_s0 0.81 | u2d_small 0.80 | u2d_s2 0.80 | u2d_short 0.80 | u3d_s1 0.79 | u3d_few 0.78 | u3d_s0 0.78 | u2d_lowres 0.64

- chosen in folds: ['u2d_3dir', 'u2d_3dir', 'u2d_3dir', 'u2d_3dir', 'u2d_3dir']; held-out minus u2d_s0: +0.018 (-0.005 to +0.044)

## vesicle (42 volumes)

u2d_s1 0.74 | u2d_s2 0.74 | u2d_s0 0.73 | u2d_small 0.71 | u2d_lowres 0.63 | u2d_short 0.60 | u3d_long 0.60 | u3d_s0 0.58 | u3d_s1 0.55 | u3d_few 0.42 | u2d_3dir 0.26

- chosen in folds: ['u2d_s1', 'u2d_s1', 'u2d_s2', 'u2d_s1', 'u2d_s1']; held-out minus u2d_s0: +0.007 (-0.037 to +0.046)
