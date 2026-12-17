# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy","scipy","scikit-learn","scikit-image","tifffile","imagecodecs"]
# ///
"""v7 candidate, three given model masks, 132 dev images: Accepts and bad Accepts on 16-bit against 8-bit."""
import sys, json, csv, numpy as np
from concurrent.futures import ProcessPoolExecutor
import pathlib; R=str(pathlib.Path(__file__).resolve().parents[3])
sys.path[:0]=[R,R+"/workspaces/yoel/judge-audit"]
import eval_suite as E
if __name__=="__main__":
    split=json.load(open(R+"/shared/splits/lamella_split.json")); dev=set(split["dev"]); assert len(dev)==132
    cl={i:c["cluster_id"] for c in split["clusters"] for i in c["ids"]}; bits={i:c["bits"] for c in split["clusters"] for i in c["ids"]}
    D={r["image_id"]:r for r in csv.DictReader(open(R+"/data/fibsem/data.csv"))}; K={r["image_id"]:r for r in csv.DictReader(open(R+"/data/fibsem/key.csv"))}
    ids=sorted(dev); sp="shared/night2/judge_v7_zero_nn.py:judge_v7_zero_nn"
    with ProcessPoolExecutor(6) as ex: rows=list(ex.map(E._eval_one_lamella,[(sp,D[i],K[i],cl[i],bits[i],False) for i in ids]))
    cut=float(np.quantile(np.concatenate([r["accs3"] for r in rows]),.25)); print("bad below",cut)
    for b in (8,16):
        X=[r for r in rows if r["bit_depth"]==b]; print(b,"bit images",len(X),"corrected first of 4",sum(r["p_first"] for r in X))
        for m in X[0]["verdict3"]:
            A=[r for r in X if r["verdict3"][m]=="accept"]
            print("  ",m,"accept",len(A),"bad",sum(r["top3_acc"]<cut for r in A),"seqs",len({r["cluster"] for r in A}),"reject",sum(r["verdict3"][m]=="reject" for r in X),"review",sum(r["verdict3"][m]=="review" for r in X))
