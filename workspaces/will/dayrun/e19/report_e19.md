# E19: Accept with three or more given 3D masks? (verdict on the top mask by agreement; cross-fitted by volume; truth = vote, which favours agreement)

## vesicle, 3 masks (42 volumes; 5% of top masks bad)

| score | mode | accepted | bad among accepted |
|---|---|---|---|
| agree | cautious (5%) | 100% | 5% |
| agree | balanced (10%) | 100% | 5% |
| agree | lenient (20%) | 100% | 5% |
| ref | cautious (5%) | 99% | 5% |
| ref | balanced (10%) | 100% | 5% |
| ref | lenient (20%) | 100% | 5% |

## vesicle, all masks (42 volumes; 0% of top masks bad)

| score | mode | accepted | bad among accepted |
|---|---|---|---|
| agree | cautious (5%) | 97% | 0% |
| agree | balanced (10%) | 97% | 0% |
| agree | lenient (20%) | 97% | 0% |
| ref | cautious (5%) | 97% | 0% |
| ref | balanced (10%) | 97% | 0% |
| ref | lenient (20%) | 97% | 0% |

## placenta, 3 masks (16 volumes; 3% of top masks bad)

| score | mode | accepted | bad among accepted |
|---|---|---|---|
| agree | cautious (5%) | 99% | 3% |
| agree | balanced (10%) | 99% | 3% |
| agree | lenient (20%) | 99% | 3% |
| ref | cautious (5%) | 94% | 3% |
| ref | balanced (10%) | 94% | 3% |
| ref | lenient (20%) | 94% | 3% |

## placenta, all masks (16 volumes; 0% of top masks bad)

| score | mode | accepted | bad among accepted |
|---|---|---|---|
| agree | cautious (5%) | 92% | 0% |
| agree | balanced (10%) | 92% | 0% |
| agree | lenient (20%) | 92% | 0% |
| ref | cautious (5%) | 94% | 0% |
| ref | balanced (10%) | 94% | 0% |
| ref | lenient (20%) | 94% | 0% |

## Cut-offs on the top mask's agreement, all given masks, fitted on all loop + sealed volumes

- vesicle: top masks' agreement ranges 0.748 to 0.782; accept from {'cautious': 0.748, 'balanced': 0.748, 'lenient': 0.748} (0 of 42 tops bad)
- placenta: top masks' agreement ranges 0.792 to 0.866; accept from {'cautious': 0.792, 'balanced': 0.792, 'lenient': 0.792} (0 of 16 tops bad)
