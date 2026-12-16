"""Look half only: how often each line check puts the proofread mask first, alone and with version 5. Ties share first place."""
import sys; sys.path.insert(0, "..")
import numpy as np, pandas as pd, viewer as v
from scipy.stats import rankdata
L=[i for n,i in enumerate(v.DEV) if v.IS_LOOK[n]]; sq=np.array([v.SEQ[i] for i in L]); b16=np.array([v.BITS[s]==16 for s in sq])
t=pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "lines_scores_look.csv").set_index(["image","mask"])
v5=v.MEASURES[v.JUDGE][v.IS_LOOK]
def cr(s): top=s==s.max(1,keepdims=True); return top[:,0]/top.sum(1)
seq=lambda c: pd.Series(c).groupby(sq).mean().mean()
base=cr(v5); rows=[]
S={c:t[c].unstack().loc[L,v.MAKERS].to_numpy() for c in t}
for c,n in (("edge_on_boundary (Will, 15 Dec)","WILL all edges"),("edge_on_disputed_boundary (Will, 15 Dec)","WILL disputed edges")): S[n]=v.MEASURES[c][v.IS_LOOK]
rk=lambda s: rankdata(s,axis=1)
def line(n,s):
    a=cr(s); avg=cr((rk(s)+rk(v5))/2)
    two=np.where(rk(-v5)<=2,s,-np.inf); c2=cr(two)
    return dict(check=n,right=a.sum(),per_seq=seq(a),r8=a[~b16].sum(),r16=a[b16].sum(),fixes=((a>base)).sum(),breaks=(a<base).sum(),avg_right=avg.sum(),avg_seq=seq(avg),top2_right=c2.sum(),top2_seq=seq(c2))
r=pd.DataFrame([line(n,s) for n,s in S.items()])
print("v5",base.sum(),round(seq(base),3),"8bit",base[~b16].sum(),"16bit",base[b16].sum(),"n",len(L),"n16",b16.sum())
pd.set_option("display.width",250); print(r.sort_values("per_seq",ascending=False).round(3).to_string(index=False))
print(t.loc["img_0121"].loc[v.MAKERS].T.round(4).to_string())
