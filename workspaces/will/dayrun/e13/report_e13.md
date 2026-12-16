# E13: where the reference goes wrong (given 3D masks, one at a time, truth = vote)

## vesicle

- all masks by true kind: {'too thin': 184, 'too thick': 143, 'missed objects': 9}
- 50 most wrong: scored too high 15, too low 35; by kind: {'too thin': 30, 'too thick': 18, 'missed objects': 2}
- scored too high (bad masks it trusts), by kind: {'too thick': 11, 'too thin': 4}
- volumes among the 50: {'CryoET027': 5, 'CryoET010': 4, 'CryoET041': 4, 'CryoET009': 4, 'CryoET039': 4, 'CryoET046': 3}
- order inside a volume against image condition (Spearman over 42 volumes): {'img_noise': np.float64(-0.04), 'img_contrast': np.float64(-0.04), 'img_sharpness': np.float64(-0.01), 'img_stripes': np.float64(0.07), 'img_brightness': np.float64(-0.15), 'img_dark_share': np.float64(0.04)}
- mean gap by kind (positive = the reference is too kind to that kind of mistake): {'missed objects': -0.03, 'too thick': 0.08, 'too thin': -0.06}

## placenta

- all masks by true kind: {'too thin': 130, 'too thick': 30}
- 50 most wrong: scored too high 24, too low 26; by kind: {'too thin': 45, 'too thick': 5}
- scored too high (bad masks it trusts), by kind: {'too thin': 23, 'too thick': 1}
- volumes among the 50: {'WL010': 9, 'WL018': 7, 'WL009': 4, 'WL004': 4, 'WL002': 4, 'WL001': 4}
- order inside a volume against image condition (Spearman over 16 volumes): {'img_noise': np.float64(0.2), 'img_contrast': np.float64(-0.23), 'img_sharpness': np.float64(0.26), 'img_stripes': np.float64(-0.05), 'img_brightness': np.float64(-0.24), 'img_dark_share': np.float64(0.13)}
- mean gap by kind (positive = the reference is too kind to that kind of mistake): {'too thick': -0.01, 'too thin': 0.0}
