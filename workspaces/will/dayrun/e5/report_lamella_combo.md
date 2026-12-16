# E5 lamella: rank averages chosen inside folds (one given mask)

- spot, chosen in folds: 0.86 (0.77 to 0.92)
- spot, shape_frag alone: 0.84 (0.73 to 0.91)
- spot, chosen minus shape_frag: +0.02 (-0.06 to +0.11)
- chosen per fold: shape_frag+e3_ens_dice, shape_frag+e3_ens_dice+sam2_amg_bf, shape_frag+e3_ens_dice, shape_frag+e3_ens_dice+sam2_amg_bf, shape_frag+e3_ens_dice

- corrected first, chosen in folds: 34% per image
- chosen per fold: e3_ens_dice+fit_edge, fit_edge+e2_s2_probe, fit_edge+e2_s2_probe, sam2_amg_bf+fit_edge, e3_ens_dice+sam2_amg_bf+fit_edge
