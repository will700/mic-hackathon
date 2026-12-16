### How well each technique catches each kind of mistake (AUROC, either direction; 0.5 = blind)


#### lamella (value < 0.5 means it catches the kind in the unexpected direction)

| technique    |   class |   extra |   merged |   missing |   split |   thick |   thin |
|:-------------|--------:|--------:|---------:|----------:|--------:|--------:|-------:|
| agree_ds     |    0.74 |    0.83 |     0.42 |      0.69 |    0.76 |    0.8  |   0.68 |
| agree_fitw   |    0.75 |    0.83 |     0.4  |      0.69 |    0.75 |    0.81 |   0.7  |
| agree_median |    0.82 |    0.82 |     0.38 |      0.68 |    0.73 |    0.81 |   0.7  |
| agree_size   |    0.72 |    0.94 |     0.37 |      0.65 |    0.88 |    0.73 |   0.59 |
| agree_vote   |    0.76 |    0.83 |     0.41 |      0.69 |    0.75 |    0.81 |   0.7  |
| cond_dark    |    0.84 |    0.63 |     0.33 |      0.73 |    0.6  |    0.69 |   0.68 |
| fit_edge     |    0.82 |    0.9  |     0.35 |      0.74 |    0.85 |    0.85 |   0.69 |
| fit_fisher   |    0.71 |    0.63 |     0.4  |      0.69 |    0.58 |    0.65 |   0.66 |
| fit_self     |    0.61 |    0.85 |     0.52 |      0.61 |    0.74 |    0.73 |   0.57 |
| fit_tex      |    0.6  |    0.6  |     0.36 |      0.6  |    0.57 |    0.55 |   0.57 |
| shape_area   |    0.72 |    0.71 |     0.41 |      0.68 |    0.66 |    0.73 |   0.63 |
| shape_frag   |    0.82 |    0.9  |     0.18 |      0.71 |    0.97 |    0.76 |   0.68 |
| shape_layer  |    0.71 |    0.84 |     0.34 |      0.6  |    0.86 |    0.67 |   0.62 |
| shape_rough  |    0.72 |    0.95 |     0.42 |      0.62 |    0.95 |    0.69 |   0.56 |
| shape_thick  |    0.55 |    0.75 |     0.57 |      0.56 |    0.8  |    0.56 |   0.49 |

Gaps (best under 0.7): none

#### placenta (value < 0.5 means it catches the kind in the unexpected direction)

| technique    |   extra |   merged |   missing |   split |   thick |   thin |
|:-------------|--------:|---------:|----------:|--------:|--------:|-------:|
| agree_ds     |    0.74 |     0.28 |      0.9  |    0.42 |    0.57 |   0.86 |
| agree_fitw   |    0.78 |     0.35 |      0.94 |    0.48 |    0.58 |   0.88 |
| agree_median |    0.72 |     0.29 |      0.9  |    0.42 |    0.54 |   0.9  |
| agree_size   |    0.68 |     0.36 |      0.76 |    0.5  |    0.68 |   0.64 |
| agree_vote   |    0.78 |     0.34 |      0.93 |    0.48 |    0.58 |   0.88 |
| cond_dark    |    0.66 |     0.44 |      0.77 |    0.37 |    0.71 |   0.81 |
| fit_edge     |    0.8  |     0.27 |      0.72 |    0.36 |    0.55 |   0.61 |
| fit_fisher   |    0.72 |     0.14 |      0.76 |    0.44 |    0.46 |   0.7  |
| fit_self     |    0.64 |     0.27 |      0.89 |    0.4  |    0.33 |   0.92 |
| fit_tex      |    0.39 |     0.26 |      0.74 |    0.12 |    0.3  |   0.61 |
| shape_area   |    0.4  |     0.6  |      0.6  |    0.63 |    0.56 |   0.72 |
| shape_frag   |    0.58 |     0.53 |      0.72 |    0.62 |    0.57 |   0.8  |
| shape_frame  |    0.61 |     0.59 |      0.59 |    0.64 |    0.55 |   0.72 |
| shape_rough  |    0.65 |     0.35 |      0.84 |    0.36 |    0.45 |   0.77 |
| shape_thick  |    0.32 |     0.39 |      0.62 |    0.27 |    0.34 |   0.65 |
| shape_zjump  |    0.66 |     0.37 |      0.77 |    0.4  |    0.59 |   0.68 |

Gaps (best under 0.7): none

#### vesicle (value < 0.5 means it catches the kind in the unexpected direction)

| technique    |   extra |   merged |   missing |   split |   thick |   thin |
|:-------------|--------:|---------:|----------:|--------:|--------:|-------:|
| agree_ds     |    0.76 |     0.51 |      0.81 |    0.72 |    0.75 |   0.76 |
| agree_fitw   |    0.55 |     0.42 |      0.9  |    0.73 |    0.61 |   0.77 |
| agree_median |    0.71 |     0.54 |      0.89 |    0.73 |    0.7  |   0.78 |
| agree_size   |    0.73 |     0.57 |      0.77 |    0.66 |    0.69 |   0.63 |
| agree_vote   |    0.69 |     0.51 |      0.87 |    0.75 |    0.7  |   0.83 |
| cond_dark    |    0.57 |     0.54 |      0.55 |    0.5  |    0.66 |   0.47 |
| fit_edge     |    0.54 |     0.52 |      0.66 |    0.64 |    0.67 |   0.67 |
| fit_fisher   |    0.4  |     0.43 |      0.73 |    0.7  |    0.37 |   0.66 |
| fit_self     |    0.45 |     0.48 |      0.67 |    0.55 |    0.53 |   0.61 |
| fit_tex      |    0.53 |     0.45 |      0.8  |    0.65 |    0.57 |   0.66 |
| shape_area   |    0.52 |     0.53 |      0.69 |    0.57 |    0.57 |   0.49 |
| shape_frag   |    0.7  |     0.56 |      0.77 |    0.75 |    0.67 |   0.65 |
| shape_frame  |    0.67 |     0.54 |      0.5  |    0.33 |    0.58 |   0.41 |
| shape_rough  |    0.45 |     0.54 |      0.59 |    0.61 |    0.55 |   0.62 |
| shape_thick  |    0.41 |     0.47 |      0.66 |    0.73 |    0.51 |   0.66 |
| shape_zjump  |    0.5  |     0.59 |      0.39 |    0.37 |    0.59 |   0.48 |

Gaps (best under 0.7): merged 0.59
