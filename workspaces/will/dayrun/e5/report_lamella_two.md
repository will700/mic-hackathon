# Lamella, two given model masks: which check picks the better one? (396 pairs, 42 sequences; luck 50%)

| check | picks the better (per sequence, 95%) | quality lost (pixel share) |
|---|---|---|
| fit_edge | 75% (67% to 82%) | 0.0006 |
| e3_ens_dice | 70% (61% to 79%) | 0.0006 |
| shape_frag | 68% (60% to 75%) | 0.0008 |
| e2_s2_probe | 68% (60% to 75%) | 0.0009 |
| sam2_amg_bf | 66% (58% to 74%) | 0.0007 |
| fit_self | 59% (49% to 68%) | 0.0012 |
| shape_layer | 52% (43% to 61%) | 0.0015 |
| random | 50% | 0.0019 |