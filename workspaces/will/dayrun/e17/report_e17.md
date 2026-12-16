# E17: reference trained on loop volumes, Accept cut-offs set on sealed volumes

## vesicle: trained on 28 loop volumes, calibrated on 14 sealed volumes (112 masks, 26% bad)
- order inside a volume on sealed: 0.60; spot 0.65
- accept from {'cautious': 0.762, 'balanced': 0.758, 'lenient': 0.751} (earlier, half-trained: {'cautious': 0.759, 'balanced': 0.754, 'lenient': 0.739})
- cautious: accepts 38% with 2% bad (in-sample on sealed)
- balanced: accepts 40% with 7% bad (in-sample on sealed)
- lenient: accepts 49% with 20% bad (in-sample on sealed)

## placenta: trained on 11 loop volumes, calibrated on 5 sealed volumes (50 masks, 26% bad)
- order inside a volume on sealed: 0.88; spot 0.93
- accept from {'cautious': 0.823, 'balanced': 0.819, 'lenient': 0.799} (earlier, half-trained: {'cautious': 0.814, 'balanced': 0.803, 'lenient': 0.766})
- cautious: accepts 62% with 3% bad (in-sample on sealed)
- balanced: accepts 70% with 9% bad (in-sample on sealed)
- lenient: accepts 92% with 20% bad (in-sample on sealed)
