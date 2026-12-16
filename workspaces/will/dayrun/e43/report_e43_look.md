# E43: Fred's faint-border weighting in judge v6, corrected mask first among the 4 given (look half: 65 images, 21 sequences; luck 25%)

| images | rule | per image | per sequence |
|---|---|---|---|
| all (65) | v6 | 67.7% | 60.9% |
| all (65) | v6 + faint borders | 55.4% | 50.8% |
| 8-bit (57) | v6 | 70.2% | 58.1% |
| 8-bit (57) | v6 + faint borders | 56.1% | 46.3% |
| 16-bit (8) | v6 | 50.0% | 77.8% |
| 16-bit (8) | v6 + faint borders | 50.0% | 77.8% |

Images fixed 2, broken 10 (sequences fixed: ['c25', 'c52']; broken: ['c02', 'c03', 'c09', 'c29', 'c38', 'c44', 'c53']).