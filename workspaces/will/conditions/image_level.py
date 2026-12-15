"""Image-level conditions vs each model's error: Spearman rho per model, 95% interval re-drawing milling sequences."""
import json; from pathlib import Path; import numpy as np
from scipy.stats import spearmanr
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
R = json.load(open(ROOT/"data/_work/conditions/lamella.json"))
def mat_err(r,m,mat):
    d=r["mat"].get(mat); 
    if not d: return None
    return d[m]["err"]
TARGETS={"all pixels":lambda r,m:r["err"][m],"lamella":lambda r,m:mat_err(r,m,"lamella"),
         "vacuum":lambda r,m:mat_err(r,m,"vacuum"),"Pt":lambda r,m:mat_err(r,m,"Pt")}
STATS=["lam_grey","vac_grey","sep_lam_vac","sep_lam_pt","noise","curtain_lam","lam_grey_spread","lam_area","crack_area","sat","raw_range","bits"]
seqs=sorted({r["seq"] for r in R}); rng=np.random.default_rng(0)
print("| Condition | Target | model_1 | model_2 | model_3 |"); print("|---|---|---|---|---|")
for s in STATS:
  for t,fn in TARGETS.items():
    cells=[]; strong=False
    for m in ("model_1","model_2","model_3"):
      pts=[(r["img"][s] if s!="bits" else r["bits"],fn(r,m),r["seq"]) for r in R]
      pts=[p for p in pts if p[0] is not None and p[1] is not None]
      x=np.array([p[0] for p in pts]);y=np.array([p[1] for p in pts]);g=np.array([p[2] for p in pts])
      rho=spearmanr(x,y)[0]; bs=[]
      for _ in range(500):
        pick=rng.choice(seqs,len(seqs)); idx=np.concatenate([np.nonzero(g==q)[0] for q in pick])
        if len(set(x[idx]))>1: bs.append(spearmanr(x[idx],y[idx])[0])
      lo,hi=np.nanpercentile(bs,[2.5,97.5])
      sig=(lo>0 or hi<0) and abs(rho)>=0.3; strong|=sig
      cells.append(("**%+.2f**" if sig else "%+.2f")%rho+f" ({lo:+.2f} to {hi:+.2f})")
    if strong: print(f"| {s} | {t} | "+" | ".join(cells)+" |")
