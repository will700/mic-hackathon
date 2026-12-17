# Quick Check: 1-Mask `--object other` — Loose Pieces Only vs Smooth `fit_edge`

## 1. Spot (AUROC for worst quarter across images/volumes — queue ordering)
| dataset                  |   loose_only |   v6_edge_only |   v5_other |   v6_other |   loose_85_15 |
|:-------------------------|-------------:|---------------:|-----------:|-----------:|--------------:|
| lamella (3 given)        |        0.836 |          0.758 |      0.836 |      0.853 |         0.847 |
| lamella (own/all)        |        0.876 |          0.91  |      0.878 |      0.906 |         0.883 |
| mito (own/all)           |        0.619 |          0.804 |      0.747 |      0.679 |         0.631 |
| nuclei BBBC038 (8 cands) |        0.857 |          0.794 |      0.847 |      0.846 |         0.849 |
| placenta (own/all)       |        0.76  |          0.695 |      0.892 |      0.874 |         0.797 |
| synapse (own/all)        |        0.831 |          0.835 |      0.907 |      0.865 |         0.837 |
| vesicle (own/all)        |        0.916 |          0.751 |      0.911 |      0.918 |         0.917 |

## 2. Order (Mean Spearman within an image/volume — comparing 2 masks)
| dataset                  |   loose_only |   v6_edge_only |   v5_other |   v6_other |   loose_85_15 |
|:-------------------------|-------------:|---------------:|-----------:|-----------:|--------------:|
| lamella (3 given)        |        0.569 |          0.538 |      0.569 |      0.58  |         0.591 |
| lamella (own/all)        |        0.747 |          0.84  |      0.752 |      0.795 |         0.774 |
| mito (own/all)           |        0.125 |          0.543 |      0.368 |      0.241 |         0.153 |
| nuclei BBBC038 (8 cands) |        0.522 |          0.671 |      0.602 |      0.596 |         0.562 |
| placenta (own/all)       |        0.414 |          0.549 |      0.621 |      0.572 |         0.435 |
| synapse (own/all)        |        0.692 |          0.634 |      0.797 |      0.744 |         0.706 |
| vesicle (own/all)        |        0.633 |          0.403 |      0.631 |      0.633 |         0.632 |
