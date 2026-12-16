# Workstation Benchmark: Active-Region LOO-STAPLE vs Median Dice

## VESICLE (56.0s)
- **Given labelled (5 vols):** Median Spear=0.892 (Lost=0.0050) | **LOO-STAPLE Spear=0.976 (Lost=0.0014)** | LOO-Soft Spear=0.848
- **Given 3-mask draws (50 draws):** Median Spear=0.630 (Lost=0.0027) | **LOO-STAPLE Spear=-0.090 (Lost=0.0381)** | LOO-Soft Spear=0.620
- **Outlier stress (+3 garbage masks):** Median Spear=0.786 | **LOO-STAPLE Spear=0.610**
- **Own 11 trained models (all 47 vols, truth=vote):** Median Spear=0.736 (Lost=0.0321) | **LOO-STAPLE Spear=0.857 (Lost=0.0111)** | LOO-Soft Spear=0.900
- **Own 11 trained models (labelled 5 vols, REAL labels):** Median Spear=0.716 (Lost=0.0374) | **LOO-STAPLE Spear=0.787 (Lost=0.0364)**
- **Own 3-model draws (235 draws):** Median Spear=0.594 (Lost=0.0170) | **LOO-STAPLE Spear=0.547 (Lost=0.0225)**

## PLACENTA (227.7s)
- **Given labelled (2 vols):** Median Spear=0.640 (Lost=0.0333) | **LOO-STAPLE Spear=0.409 (Lost=0.0320)** | LOO-Soft Spear=0.732
- **Given 3-mask draws (20 draws):** Median Spear=0.475 (Lost=0.0023) | **LOO-STAPLE Spear=0.325 (Lost=0.0105)** | LOO-Soft Spear=0.475
- **Outlier stress (+3 garbage masks):** Median Spear=0.841 | **LOO-STAPLE Spear=0.402**
- **Own 11 trained models (all 18 vols, truth=vote):** Median Spear=0.614 (Lost=0.0306) | **LOO-STAPLE Spear=0.653 (Lost=0.0345)** | LOO-Soft Spear=0.714
- **Own 11 trained models (labelled 2 vols, REAL labels):** Median Spear=0.782 (Lost=0.0135) | **LOO-STAPLE Spear=0.941 (Lost=0.0071)**
- **Own 3-model draws (90 draws):** Median Spear=0.372 (Lost=0.0304) | **LOO-STAPLE Spear=0.406 (Lost=0.0268)**

