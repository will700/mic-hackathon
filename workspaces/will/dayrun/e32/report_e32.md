# E32: a lab sets its own one-mask Accept limit from k checked volumes (target 10% bad; truth = vote)

## vesicle: 42 volumes, 462 model masks, 50% bad (vote Dice below 0.815)

| lab's masks | k checked volumes | draws with a cut | accepted (median, 10th to 90th) | bad among accepted (median, 90th; share of draws over 10% / 20%) |
|---|---|---|---|---|
| all 11 models | 1 | 78% | 49% (0% to 89%) | 18%, 45%; 85% / 45% |
| all 11 models | 2 | 96% | 51% (19% to 68%) | 16%, 29%; 63% / 36% |
| all 11 models | 3 | 98% | 45% (22% to 65%) | 15%, 26%; 58% / 26% |
| all 11 models | 5 | 100% | 33% (26% to 63%) | 10%, 27%; 50% / 24% |
| all 11 models | 10 | 100% | 34% (28% to 57%) | 9%, 23%; 48% / 18% |
| one model (u3d_s0) | 1 | 40% | 0% (0% to 32%) | 0%, 8%; 6% / 0% |
| one model (u3d_s0) | 2 | 61% | 11% (0% to 40%) | 0%, 19%; 12% / 0% |
| one model (u3d_s0) | 3 | 75% | 15% (0% to 44%) | 0%, 19%; 11% / 1% |
| one model (u3d_s0) | 5 | 94% | 32% (5% to 49%) | 7%, 20%; 13% / 10% |
| one model (u3d_s0) | 10 | 98% | 34% (16% to 47%) | 8%, 18%; 14% / 10% |

## placenta: 16 volumes, 176 model masks, 20% bad (vote Dice below 0.832)

| lab's masks | k checked volumes | draws with a cut | accepted (median, 10th to 90th) | bad among accepted (median, 90th; share of draws over 10% / 20%) |
|---|---|---|---|---|
| all 11 models | 1 | 88% | 90% (0% to 98%) | 15%, 19%; 71% / 7% |
| all 11 models | 2 | 98% | 94% (61% to 98%) | 16%, 20%; 64% / 9% |
| all 11 models | 3 | 100% | 91% (71% to 98%) | 13%, 21%; 60% / 21% |
| all 11 models | 5 | 100% | 89% (77% to 98%) | 6%, 23%; 38% / 26% |
| all 11 models | 10 | 100% | 91% (83% to 94%) | 11%, 27%; 56% / 18% |
| one model (u3d_s0) | 1 | 84% | 40% (0% to 80%) | 0%, 0%; 0% / 0% |
| one model (u3d_s0) | 2 | 96% | 57% (14% to 86%) | 0%, 0%; 0% / 0% |
| one model (u3d_s0) | 3 | 100% | 69% (31% to 85%) | 0%, 0%; 0% / 0% |
| one model (u3d_s0) | 5 | 100% | 73% (45% to 91%) | 0%, 0%; 0% / 0% |
| one model (u3d_s0) | 10 | 100% | 83% (67% to 100%) | 0%, 17%; 20% / 0% |
