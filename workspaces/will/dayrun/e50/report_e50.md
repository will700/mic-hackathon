# E50: one mask of an unknown object: judge_general's map against a plain border band, 3D, real labels

_16 Dec 2026, 20:10 UK, Will's day run (headless Claude). Status: done. Code `general_map.py` (judge_v6 unchanged; scoring as E48 / E6)._

**Answer: keep judge_general's map ("weak image edges on the mask's border").** On real model mistakes with real labels it finds about a quarter of a mask's wrong voxels in the first 10% of the volume (SynapseNet 24%, mitochondria 25%; random 12%), about as much as all 11 masks together (SynapseNet 26%, E48). A plain border band with no image is close behind (-1.0 and -1.3 points, intervals below zero), so unlike on lamella (E42) the image adds a little in 3D. Nothing to change.

## mito: 21 volumes, 168 masks

| map | 5% | 10% | 20% |
|---|---|---|---|
| general | 13% | 25% | 42% |
| band | 12% | 23% | 41% |
| random | 6% | 12% | 24% |

band minus general at 10%: -0.013 (-0.020 to -0.006)

## synapse: 55 volumes, 605 masks

| map | 5% | 10% | 20% |
|---|---|---|---|
| general | 13% | 24% | 43% |
| band | 12% | 23% | 42% |
| random | 6% | 12% | 24% |

band minus general at 10%: -0.010 (-0.014 to -0.006)
