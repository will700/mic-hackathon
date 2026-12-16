# E21: corrected lamella mask first, 16-bit against 8-bit (132 dev images; luck 25%)

16-bit: 19 images in 6 sequences; 8-bit: 113 images. Per sequence = each milling sequence counted once.

| Check | 8-bit per image | 8-bit per sequence | 16-bit per image | 16-bit per sequence (95% interval) |
|---|---|---|---|---|
| sam2_amg_bf | 26% | 29% | 47% | 47% (14% to 83%) |
| sam2_prm_iou | 27% | 35% | 47% | 47% (14% to 81%) |
| e2_dino_probe | 27% | 18% | 37% | 43% (9% to 76%) |
| sw_boundary_smooth | 43% | 37% | 58% | 39% (11% to 72%) |
| sw_neg_lamella_pieces | 33% | 31% | 27% | 33% (18% to 47%) |
| sw_energy_l1 | 65% | 54% | 32% | 26% (0% to 59%) |
| e2_s2_fisher | 27% | 26% | 26% | 25% (3% to 58%) |
| microsam_amg_bf | 25% | 25% | 25% | 25% (25% to 25%) |
| sam2_amg_pur | 17% | 18% | 21% | 24% (2% to 57%) |
| e3_ens_unc | 35% | 34% | 26% | 24% (0% to 57%) |
| e2_s2_probe | 35% | 41% | 16% | 21% (2% to 55%) |
| microsam_prm_iou | 24% | 30% | 47% | 19% (0% to 44%) |
| microsam_lo_prm_iou | 24% | 30% | 47% | 19% (0% to 44%) |
| e2_dino_fisher | 14% | 10% | 5% | 17% (0% to 50%) |
| e4_rca_max | 26% | 28% | 32% | 14% (0% to 31%) |
| microsam_lo_amg_bf | 26% | 23% | 21% | 13% (3% to 25%) |
| microsam_lo_amg_pur | 32% | 29% | 21% | 13% (4% to 21%) |
| e4_rca_mean | 12% | 17% | 5% | 3% (0% to 8%) |
| e3_ens_med | 37% | 28% | 0% | 0% (0% to 0%) |
| e3_ens_dice | 37% | 32% | 0% | 0% (0% to 0%) |
| e3_ens_soft | 29% | 27% | 0% | 0% (0% to 0%) |
| sw_edge_on_disputed_boundary | 19% | 17% | 0% | 0% (0% to 0%) |

Best check chosen on 5 of the 6 16-bit sequences, scored on the 6th: 14% per sequence (held-out values 17%, 67%, 0%, 0%, 0%, 0%); chosen: sam2_amg_bf, sam2_amg_bf, sw_boundary_smooth, sam2_prm_iou, sam2_amg_bf, sam2_amg_bf.
energy_l1 on the same 6 sequences: 26%.