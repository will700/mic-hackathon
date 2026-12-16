# E42: one lamella mask, error maps without model weights (132 dev images, 396 given model masks; per sequence)

| map | wrong pixels in the top 5% | top 10% |
|---|---|---|
| Fred border step | 84% | 85% (81% to 89%) |
| border band, no image (baseline) | 86% | 86% (83% to 90%) |
| random | 5% | 10% (10% to 10%) |
| v6 weightless (self-fit) | 11% | 23% (19% to 27%) |
| v6 with model | 88% | 95% (92% to 97%) |

Fred minus the plain border band at 10%, per sequence: -1.2% (-1.5% to -1.0%).

Fred minus v6 weightless at 10%, per sequence: +62.1% (+56.9% to +67.1%). v6 weightless map time: median 0.4 s per mask.