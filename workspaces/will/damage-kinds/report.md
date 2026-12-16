# Damage kinds on the given placenta masks (`check.py`)

## WL014 (no label): kinds named from the vote of the other 9 masks, as % of the voted tissue

| Candidate on the site | File | thinner at the edges | small holes | chunks missing | wider at the edges | blobs added | loose specks | Sentence |
|---|---|---|---|---|---|---|---|---|
| 1 | 007 | 4.1 | 7.4 | 6.3 | 11.6 | 6.3 | 0.5 | against the other 9: wider at the edges (12% of the tissue), then small holes (7%) |
| 2 | 049 | 0.3 | 0.2 | 0.4 | 6.0 | 0.1 | 0.1 | against the other 9: wider at the edges (6% of the tissue) |
| 3 | 063 | 15.8 | 4.0 | 13.8 | 0.0 | 0.0 | 0.0 | against the other 9: thinner at the edges (16% of the tissue), then chunks missing (14%) |
| 4 | 068 | 25.1 | 5.0 | 2.8 | 0.0 | 0.0 | 0.0 | against the other 9: thinner at the edges (25% of the tissue) |
| 5 | 071 | 12.5 | 6.5 | 1.9 | 0.3 | 0.0 | 0.0 | against the other 9: thinner at the edges (13% of the tissue), then small holes (7%) |
| 6 | 086 | 4.1 | 3.2 | 16.9 | 0.2 | 0.0 | 0.0 | against the other 9: chunks missing (17% of the tissue) |
| 7 | 134 | 11.5 | 4.2 | 9.2 | 0.1 | 0.0 | 0.0 | against the other 9: thinner at the edges (12% of the tissue), then chunks missing (9%) |
| 8 | 139 | 3.9 | 5.5 | 2.2 | 8.9 | 1.9 | 0.2 | against the other 9: wider at the edges (9% of the tissue), then small holes (6%) |
| 9 | 160 | 1.0 | 0.2 | 0.0 | 4.3 | 0.1 | 0.1 | against the other 9: wider at the edges (4% of the tissue) |
| 10 | 197 | 4.4 | 3.7 | 20.9 | 0.1 | 0.0 | 0.0 | against the other 9: chunks missing (21% of the tissue) |

## WL011 and WL019 (real labels): the kind named from the other masks against the kind the real label gives

### WL011

| File | True Dice | Main kind, real label | Main kind, other masks | Same |
|---|---|---|---|---|
| 010 | 0.886 | chunks missing (17%) | chunks missing (16%) | yes |
| 035 | 0.889 | chunks missing (9%) | chunks missing (6%) | yes |
| 039 | 0.912 | chunks missing (9%) | chunks missing (7%) | yes |
| 061 | 0.846 | thinner at the edges (24%) | thinner at the edges (22%) | yes |
| 073 | 0.889 | chunks missing (9%) | chunks missing (6%) | yes |
| 128 | 0.833 | chunks missing (16%) | chunks missing (13%) | yes |
| 147 | 0.894 | thinner at the edges (19%) | thinner at the edges (16%) | yes |
| 149 | 0.888 | chunks missing (11%) | chunks missing (9%) | yes |
| 171 | 0.843 | chunks missing (23%) | chunks missing (22%) | yes |
| 190 | 0.726 | chunks missing (35%) | chunks missing (33%) | yes |

### WL019

| File | True Dice | Main kind, real label | Main kind, other masks | Same |
|---|---|---|---|---|
| 017 | 0.884 | chunks missing (10%) | chunks missing (8%) | yes |
| 020 | 0.936 | chunks missing (8%) | chunks missing (8%) | yes |
| 030 | 0.884 | chunks missing (10%) | chunks missing (8%) | yes |
| 037 | 0.887 | chunks missing (18%) | chunks missing (16%) | yes |
| 053 | 0.845 | chunks missing (23%) | chunks missing (22%) | yes |
| 056 | 0.888 | thinner at the edges (13%) | thinner at the edges (12%) | yes |
| 106 | 0.890 | chunks missing (9%) | chunks missing (8%) | yes |
| 125 | 0.820 | thinner at the edges (22%) | thinner at the edges (23%) | yes |
| 137 | 0.852 | chunks missing (12%) | thinner at the edges (11%) | no |
| 175 | 0.905 | chunks missing (12%) | chunks missing (12%) | yes |

- **Main kind named right: 19 of 20** masks (in the real label's top two: 20 of 20).
- True main kinds: thinner at the edges 4, chunks missing 16; always naming the commonest would be right for 16 of 20.
- Each kind's share from the other masks against its share from the real label (rank correlation over the 20 masks; mean true share): thinner at the edges 0.92 (6.2%), small holes 0.82 (3.5%), chunks missing 0.98 (12.0%), wider at the edges 0.58 (0.7%), blobs added 0.58 (0.6%), loose specks 0.68 (0.0%).
