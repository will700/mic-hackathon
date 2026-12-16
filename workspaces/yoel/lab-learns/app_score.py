# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas"]
# ///
"""Does a limit from the person's answers hold with the score the APP has for one mask (shared/app/mask_inbox/judge, few(): the average of ten checks)?
learns.py used the score of the general judge. Same play(). Run from the repo root: uv run workspaces/yoel/lab-learns/app_score.py"""
import json, sys
import numpy as np, pandas as pd, learns
N = json.load(open("shared/app/mask_inbox/judge/numbers.json"))["one_mask"]
O = learns.O
def sets():
    m = learns.load("design"); s = pd.read_csv(O/"design"/"scores.csv.gz"); s = s[(s.status=="ok")&(s.n_others==0)]
    t = s.pivot_table(index="mask_id", columns="technique", values="value"); print("techniques", list(t.columns))
    for k in ("lamella","vesicle","placenta"):
        P = N[k]; z = []; miss = []
        for c,sg,ce,sc,two in zip(P["checks"],P["sign"],P["centre"],P["scale"],P["two_sided"]):
            if c not in t: miss.append(c); continue
            v = (t[c]-ce)/sc; v = -v.abs() if two else v; z.append((v*sg).clip(-6,6))
        m.loc[m.dataset==k,"app"] = m.mask_id.map(pd.concat(z,axis=1).mean(axis=1)); print(k,"missing",miss)
    return m
m = sets(); print(m.groupby(["dataset","source","part"]).agg(n=("mask_id","size"),cases=("case","nunique"),recipes=("recipe","nunique"),truth=("truth_kind","first")).to_string())
line_l = json.load(open("workspaces/will/overnight/judge/params_lamella.json"))["bad_below_accuracy"]
for k in ("lamella","vesicle","placenta"):
    for src, g0 in m[m.dataset==k].groupby("source"):
        g = g0[g0.part.isin(["loop","sealed"])] if k!="lamella" else g0
        if not len(g): continue
        lines = {"lamella": [("strict .9956",line_l),("worst quarter",g.true_quality.quantile(.25))], "vesicle":[("vote .797",.797)], "placenta":[("vote .835",.835)]}[k]
        for nm,line in lines:
            g = g.assign(bad=g.true_quality<line)
            for score in ("app","one"):
                L = {r:(x[score].values,x.bad.values) for r,x in g.dropna(subset=[score]).groupby("recipe") if len(x)>=14}
                if not L: continue
                out=[]
                for n in (5,10,15):
                    for e in (0,.1):
                        A=[]
                        for r,(s,b) in L.items():
                            rng=np.random.default_rng(0); R=np.array([learns.play(s,b,n,"middle",e,True,rng) for _ in range(300)],float); A.append((R[:,0].mean(),R[:,1].sum(),R[:,2].sum()))
                        A=np.array(A); out.append(f"n{n} e{e:.0%}: {A[:,0].mean():.0%}/{A[:,2].sum()/max(A[:,1].sum(),1):.0%}")
                print(f"{k:9}{src:8}{nm:14}{score:4} labs {len(L)} bad {g.bad.mean():.0%} auc {np.nanmean([learns.auc(*v) for v in L.values()]):.2f} | "+"  ".join(out),flush=True)
