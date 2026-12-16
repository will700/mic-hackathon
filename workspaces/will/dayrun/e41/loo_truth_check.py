# E41 robustness: the same draws scored against each given mask's fixed leave-one-out Dice (vote of the 7 other given masks; includes the other masks of the draw, which slightly favours agreement). Run from the repo root with numpy pandas scipy torch tifffile imagecodecs scikit-image scikit-learn.
import runpy, sys, numpy as np, pandas as pd, glob, json
sys.argv=['x']; import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path('workspaces/will/dayrun/e46/accept_small.py')
from scipy.stats import spearmanr
L, draw_ids, REPO = G['L'], G['draw_ids'], G['REPO']
R=[]
for f in glob.glob(f"{REPO}/data/_work/dayrun/e41/*.json"):
    d=json.load(open(f))
    for r,(kind,ids) in zip(d["rows"], draw_ids(d["case"], d["ds"])):
        if kind!="given": continue
        t=np.array([float(L.loo[i]) for i in ids]); ref=np.array(r["ref"]); ag=np.array(r["agree"]); v6=np.array(r["v6"])
        avg=pd.Series(ref).rank().values+pd.Series(ag).rank().values
        for n,s in (("v6",v6),("avg",avg),("ref",ref)):
            R.append(dict(ds=d["ds"],case=d["case"],k=r["k"],rule=n,rho=spearmanr(s+1e-9*np.arange(len(s)),t)[0]))
R=pd.DataFrame(R); rng=np.random.default_rng(0)
for (ds,k),g in R.groupby(["ds","k"]):
    p=g.groupby(["case","rule"]).rho.mean().unstack(); d=(p.avg-p.v6).values; bs=[rng.choice(d,len(d)).mean() for _ in range(2000)]
    print(ds,k,"v6 %.2f avg %.2f ref %.2f  avg-v6 %+.2f (%+.2f to %+.2f)"%(p.v6.mean(),p.avg.mean(),p.ref.mean(),d.mean(),np.percentile(bs,2.5),np.percentile(bs,97.5)))
