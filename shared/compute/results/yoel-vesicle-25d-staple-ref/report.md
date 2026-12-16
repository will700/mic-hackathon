# Workstation GPU Job: 5-Slice 2.5D STAPLE-Distilled Reference Model

## VESICLE (locked variant on sealed: `s4_th`, fair_cut=0.797, bal_cut=0.572)
- **Sealed given (14 vols):** h1=0.641, s1=0.622, s4=0.631, s4_th=0.711
- **Sealed OWN models E22 check (154 masks):** order=0.961 | balanced Accept=89.6% with **38.4% bad** (fair_cut=0.797)
- **Labelled given (5 vols, REAL labels, `s4_th` ONLY):** order=0.662 | Spot AUROC=0.789

## PLACENTA (locked variant on sealed: `h1`, fair_cut=0.835, bal_cut=0.854)
- **Sealed given (5 vols):** h1=0.750, s1=0.738, s4=0.738, s4_th=0.738
- **Sealed OWN models E22 check (55 masks):** order=0.427 | balanced Accept=85.5% with **0.0% bad** (fair_cut=0.835)
- **Labelled given (2 vols, REAL labels, `h1` ONLY):** order=0.896 | Spot AUROC=0.944

