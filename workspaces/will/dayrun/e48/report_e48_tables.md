# E48: v6's STAPLE error map against disagreement and the others' majority (real labels)

Share of a mask's wrong voxels inside the blocks reviewed after 5 / 10 / 20% of the volume (mean per volume, then over volumes).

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
