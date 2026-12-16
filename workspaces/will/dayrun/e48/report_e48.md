# E48: judge v6's STAPLE error map (5+ masks) against plain disagreement and the others' majority, on real labels

_16 Dec 2026, 19:51 UK, Will's day run (headless Claude). Status: done. Code `staple_map.py` (scoring as E6); cache `data/_work/dayrun/e48/`._

**Answer: keep v6's STAPLE map; it is as good as the alternatives.** On real model mistakes (SynapseNet, 55 volumes, our 11 models' masks, real labels) every map finds 26% of a mask's wrong voxels in the first 10% of the volume (random 12%; differences under 1 point). On the 5 labelled vesicle volumes (given masks) STAPLE and the majority find 86%, plain disagreement (v6's map for 3 to 4 masks) 83% (-2.8 points, -4.6 to -1.1). Nothing to change.


## synapse: 55 volumes, 605 masks

| map | 5% | 10% | 20% |
|---|---|---|---|
| staple | 14% | 26% | 45% |
| disagreement | 15% | 26% | 44% |
| majority | 15% | 26% | 45% |
| random | 6% | 12% | 24% |

disagreement minus staple at 10%: +0.005 (-0.001 to +0.011)

majority minus staple at 10%: +0.008 (-0.000 to +0.014)

## vesicle: 5 volumes, 40 masks

| map | 5% | 10% | 20% |
|---|---|---|---|
| staple | 68% | 86% | 96% |
| disagreement | 64% | 83% | 95% |
| majority | 68% | 86% | 96% |
| random | 25% | 49% | 77% |

disagreement minus staple at 10%: -0.028 (-0.046 to -0.011)

majority minus staple at 10%: -0.003 (-0.006 to -0.001)
