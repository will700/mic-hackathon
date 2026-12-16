=== PHASE 1: GPU TTT-CNN (LOOK HALF) (n=65 imgs, 21 seqs) ===
Method                   | All Img | All Seq |  8b Seq | 16b Seq | Fred8 | Fix/Brk
------------------------------------------------------------------------------------
00_base_v6               |   67.7% |   60.9% |   58.1% |   77.8% |  0/8  | + 0/- 0
ttt_half_local+v6        |   56.9% |   55.7% |   52.0% |   77.8% |  3/8  | + 5/-12
ttt_half_local           |   40.0% |   44.2% |   39.5% |   72.2% |  4/8  | + 7/-25
ttt_half_coord+v6        |   61.5% |   42.6% |   44.2% |   33.3% |  2/8  | + 4/- 8
ttt_half_coord           |   53.8% |   36.1% |   36.6% |   33.3% |  3/8  | + 9/-18
ttt_full_coord+v6        |   52.3% |   31.2% |   36.4% |    0.0% |  2/8  | + 4/-14
ttt_full_coord           |   44.6% |   27.0% |   31.5% |    0.0% |  4/8  | +10/-25

No TTT-CNN variant beat Judge v6 by >= +1.5 pts/seq on look (base=60.9%). CHECK half untouched!
