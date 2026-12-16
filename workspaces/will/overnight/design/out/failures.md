
### many other masks (one agreement check): 50 most wrong masks

**by dataset:**

| dataset   |   false alarm (judged bad) |   missed bad (judged good) |
|:----------|---------------------------:|---------------------------:|
| lamella   |                         19 |                         21 |
| placenta  |                          6 |                          0 |
| vesicle   |                          0 |                          4 |

**by recipe:**

| recipe   |   false alarm (judged bad) |   missed bad (judged good) |
|:---------|---------------------------:|---------------------------:|
| given    |                          2 |                          0 |
| l_8bit   |                          2 |                          0 |
| l_lowres |                          0 |                         13 |
| l_noaug  |                          2 |                          4 |
| l_s0     |                          3 |                          1 |
| l_s1     |                          5 |                          1 |
| l_short  |                          4 |                          1 |
| l_small  |                          1 |                          1 |
| u2d_3dir |                          1 |                          0 |
| u2d_s0   |                          0 |                          1 |
| u2d_s1   |                          0 |                          1 |
| u2d_s2   |                          0 |                          2 |
| u3d_few  |                          2 |                          0 |
| u3d_long |                          1 |                          0 |
| u3d_s0   |                          1 |                          0 |
| u3d_s1   |                          1 |                          0 |

**by main_mistake:**

| main_mistake   |   false alarm (judged bad) |   missed bad (judged good) |
|:---------------|---------------------------:|---------------------------:|
| class          |                          1 |                         16 |
| extra          |                         10 |                          4 |
| missing        |                          1 |                          1 |
| thick          |                          6 |                          3 |
| thin           |                          7 |                          1 |

**by noise_q:**

| noise_q   |   false alarm (judged bad) |   missed bad (judged good) |
|:----------|---------------------------:|---------------------------:|
| high      |                         17 |                          7 |
| low       |                          1 |                          7 |
| mid       |                          7 |                         11 |

**by dark_share_q:**

| dark_share_q   |   false alarm (judged bad) |   missed bad (judged good) |
|:---------------|---------------------------:|---------------------------:|
| high           |                          9 |                          1 |
| low            |                          8 |                          9 |
| mid            |                          8 |                         15 |

| kind                     | dataset   | case     | recipe   |   true_quality |    rs |    rq | main_mistake   |
|:-------------------------|:----------|:---------|:---------|---------------:|------:|------:|:---------------|
| false alarm (judged bad) | placenta  | WL018    | u3d_long |          0.968 | 0.223 | 0.959 | thick          |
| missed bad (judged good) | lamella   | img_0089 | l_noaug  |          0.918 | 0.846 | 0.116 | class          |
| missed bad (judged good) | lamella   | img_0163 | l_lowres |          0.921 | 0.846 | 0.12  | class          |
| false alarm (judged bad) | placenta  | WL018    | u3d_s0   |          0.963 | 0.231 | 0.901 | thin           |
| false alarm (judged bad) | placenta  | WL018    | u3d_s1   |          0.961 | 0.215 | 0.868 | thin           |
| missed bad (judged good) | lamella   | img_0151 | l_lowres |          0.925 | 0.762 | 0.126 | class          |
| missed bad (judged good) | lamella   | img_0104 | l_s0     |          0.915 | 0.708 | 0.106 | class          |
| false alarm (judged bad) | lamella   | img_0013 | l_noaug  |          0.996 | 0.116 | 0.717 | extra          |
| missed bad (judged good) | lamella   | img_0073 | l_lowres |          0.919 | 0.707 | 0.117 | class          |
| missed bad (judged good) | lamella   | img_0168 | l_lowres |          0.925 | 0.707 | 0.125 | class          |
| false alarm (judged bad) | lamella   | img_0106 | l_short  |          0.996 | 0.139 | 0.686 | extra          |
| missed bad (judged good) | lamella   | img_0104 | l_lowres |          0.917 | 0.655 | 0.114 | class          |

### zero other masks (flat): 50 most wrong masks

**by dataset:**

| dataset   |   false alarm (judged bad) |   missed bad (judged good) |
|:----------|---------------------------:|---------------------------:|
| lamella   |                         21 |                         11 |
| placenta  |                          1 |                          0 |
| vesicle   |                          3 |                         14 |

**by recipe:**

| recipe    |   false alarm (judged bad) |   missed bad (judged good) |
|:----------|---------------------------:|---------------------------:|
| given     |                         17 |                          0 |
| l_8bit    |                          2 |                          1 |
| l_lowres  |                          0 |                          1 |
| l_noaug   |                          0 |                          2 |
| l_s0      |                          1 |                          3 |
| l_s1      |                          1 |                          3 |
| l_small   |                          0 |                          1 |
| u2d_s0    |                          1 |                          0 |
| u2d_s1    |                          0 |                          1 |
| u2d_s2    |                          1 |                          0 |
| u2d_short |                          0 |                          2 |
| u2d_small |                          1 |                          1 |
| u3d_few   |                          0 |                          5 |
| u3d_long  |                          1 |                          2 |
| u3d_s0    |                          0 |                          2 |
| u3d_s1    |                          0 |                          1 |

**by main_mistake:**

| main_mistake   |   false alarm (judged bad) |   missed bad (judged good) |
|:---------------|---------------------------:|---------------------------:|
| class          |                          0 |                          5 |
| extra          |                          0 |                         17 |
| missing        |                          2 |                          0 |
| thick          |                         16 |                          0 |
| thin           |                          7 |                          3 |

**by noise_q:**

| noise_q   |   false alarm (judged bad) |   missed bad (judged good) |
|:----------|---------------------------:|---------------------------:|
| high      |                          2 |                          6 |
| low       |                          0 |                          6 |
| mid       |                         23 |                         13 |

**by dark_share_q:**

| dark_share_q   |   false alarm (judged bad) |   missed bad (judged good) |
|:---------------|---------------------------:|---------------------------:|
| high           |                          1 |                          8 |
| low            |                         19 |                         10 |
| mid            |                          5 |                          7 |

| kind                     | dataset   | case      | recipe   |   true_quality |    rs |    rq | main_mistake   |
|:-------------------------|:----------|:----------|:---------|---------------:|------:|------:|:---------------|
| false alarm (judged bad) | lamella   | img_0135  | given    |          0.999 | 0.077 | 0.977 | thin           |
| false alarm (judged bad) | lamella   | img_0052  | given    |          0.998 | 0.054 | 0.937 | thick          |
| false alarm (judged bad) | lamella   | img_0065  | given    |          0.999 | 0.099 | 0.979 | thick          |
| false alarm (judged bad) | lamella   | img_0135  | given    |          0.999 | 0.138 | 1     | missing        |
| missed bad (judged good) | vesicle   | CryoET001 | u3d_few  |          0.68  | 0.984 | 0.133 | thin           |
| false alarm (judged bad) | lamella   | img_0065  | given    |          0.999 | 0.147 | 0.991 | missing        |
| false alarm (judged bad) | lamella   | img_0053  | given    |          0.998 | 0.053 | 0.881 | thick          |
| false alarm (judged bad) | lamella   | img_0135  | given    |          0.998 | 0.101 | 0.874 | thick          |
| missed bad (judged good) | vesicle   | CryoET018 | u3d_long |          0.709 | 0.938 | 0.179 | extra          |
| false alarm (judged bad) | lamella   | img_0092  | given    |          0.999 | 0.232 | 0.992 | thick          |
| false alarm (judged bad) | lamella   | img_0032  | given    |          0.999 | 0.213 | 0.959 | thin           |
| false alarm (judged bad) | lamella   | img_0056  | given    |          0.997 | 0.063 | 0.803 | thick          |
