"""How pervasive is each condition effect? For material x model x feature x end (low/high deciles 1-2 or 9-10):
images where the end's interior error rate beats the middle deciles (3-8), among images with any interior error;
how many images carry 80% of the end's errors; milling sequences involved; what the wrong pixels were called."""
import json; from pathlib import Path; import numpy as np
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
R = json.load(open(ROOT/"data/_work/conditions/lamella.json"))
NAMES = ["background","Pt","lamella","cracks","vacuum"]
rows_out=[]
for mat in ("lamella","Pt","vacuum","background"):
  for m in ("model_1","model_2","model_3"):
    rs=[r for r in R if mat in r["mat"]]
    to=np.sum([r["mat"][mat][m]["to"] for r in rs],0); to=to/to.sum()
    calls=", ".join(f"{NAMES[k]} {100*to[k]:.0f}%" for k in np.argsort(-to)[:2] if to[k]>.05)
    for f in ("bright","contrast","curtain","noise"):
      N=np.array([r["mat"][mat][m][f]["ni"] for r in rs],float); E=np.array([r["mat"][mat][m][f]["ei"] for r in rs],float)
      if N.shape[1]!=10: continue
      for end,sl in (("low",[0,1]),("high",[8,9])):
        mid=list(range(2,8))
        ee=E[:,sl].sum(1); ne=N[:,sl].sum(1); em=E[:,mid].sum(1); nm=N[:,mid].sum(1)
        act=(ee+em)>50
        if act.sum()<5: continue
        re_=ee/np.maximum(ne,1); rm=em/np.maximum(nm,1)
        lift=ee.sum()/ne.sum()/max(em.sum()/nm.sum(),1e-9)
        hit=(re_>rm)&act
        srt=np.sort(ee)[::-1]; k80=int(np.searchsorted(np.cumsum(srt),.8*srt.sum())+1)
        seqs=len({rs[i]["seq"] for i in np.nonzero(hit)[0]})
        rows_out.append((mat,m,f,end,lift,hit.sum(),act.sum(),seqs,k80,100*ee.sum()/ne.sum(),100*em.sum()/nm.sum(),calls))
import sys
if "all" not in sys.argv: rows_out=[r for r in rows_out if r[4]>=2 and r[5]>=0.6*r[6]]
rows_out.sort(key=lambda r:-r[4])
print("| Material | Model | Condition | End | Error % end vs middle | Lift | Images where end is worse | Seqs | Images carrying 80% | Wrong pixels called |")
print("|---|---|---|---|---|---|---|---|---|---|")
for r in rows_out: print(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[9]:.2f} vs {r[10]:.2f} | {r[4]:.1f} | {r[5]}/{r[6]} | {r[7]} | {r[8]} | {r[11]} |")
