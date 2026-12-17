# Objective 5: Prioritization & `judge_general` Skewness Guard on Zero-NN `judge_v6 @ 113ece8b`

Runtime: `145.6s` | Smoke: `False` | Zero neural weights, zero holdout.

## 5A: Submodular Diverse Worst-Z-Slice 3D Prioritization (Zero-NN `113ece8b` Maps)

| Dataset | K Slices | Uniform Z Err% | Naive Top-K Z Err% (×Unif) | Diverse Top-K Z (dz>=3) Err% (×Unif) | Distinct 3D Error Blobs Hit: Naive vs Diverse |
|---|---:|---:|---|---|---|
| vesicle (5 real-GT vols) | 3 | 2.7% | 6.4% (2.37×) | **6.0% (2.23×)** | 10.1% vs **12.8%** |
| vesicle (5 real-GT vols) | 5 | 4.4% | 10.2% (2.32×) | **9.2% (2.09×)** | 13.2% vs **18.6%** |
| placenta (2 real-GT vols) | 3 | 1.2% | 1.7% (1.36×) | **1.7% (1.34×)** | 3.8% vs **4.6%** |
| placenta (2 real-GT vols) | 5 | 2.0% | 2.8% (1.41×) | **2.7% (1.36×)** | 5.3% vs **6.7%** |

## 5B: Cost-Aware `EVI-per-Second` vs `sure_then_big` on Zero-NN `judge_v6 @ 113ece8b` (Lamella 3-Mask)

Review images under `113ece8b` Balanced mode: `38` (with disputed regions >= 60 px).
| Human Error | Strategy | Wrong Pixels Fixed in First 60s of Review | Net Pixels Fixed (All Sure/Top Regions) | Mean Sec / Real Bug Caught |
|---:|---|---:|---:|---:|
| 0% | `biggest` | +30612 px | +87161 px | 10.8s |
| 0% | `sure_then_big` | +48960 px | +87161 px | 10.8s |
| 0% | `evi_per_sec` | +52159 px | +87161 px | 10.8s |
| 10% | `biggest` | +8302 px | +16358 px | 11.9s |
| 10% | `sure_then_big` | +42030 px | +11563 px | 11.8s |
| 10% | `evi_per_sec` | +32204 px | +21362 px | 11.8s |
| 20% | `biggest` | -29847 px | -63620 px | 13.5s |
| 20% | `sure_then_big` | +30408 px | -55801 px | 13.3s |
| 20% | `evi_per_sec` | -1730 px | -66506 px | 13.2s |

## 5C: `judge_general` Automatic One-Sided Skewness Guard (Zero-NN, No Object Name Needed)

| Dataset (as `--object other`) | Skewness Flag Fired? | Plain `judge_general` Spearman | Skew-Guarded `judge_general` Spearman |
|---|---|---:|---:|
| placenta (2 real-GT vols) | 2/2 | 0.445 | **0.957** |
| vesicle (5 real-GT vols) | 0/5 | 0.976 | **0.976** |

