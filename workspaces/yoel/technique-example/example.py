"""One technique per pillar on one lamella dev image (img_0096), drawn for the team. Simplified versions of Will's
signals: brightness only, half resolution. The key is read only to label the human-corrected mask.
Run from the repo root: uv run --with numpy,scipy,tifffile,imagecodecs,matplotlib python workspaces/yoel/technique-example/example.py"""
import csv,json,sys,numpy as np,tifffile
from pathlib import Path
from scipy import ndimage as ndi
R=Path.cwd();D=R/"data/fibsem"
rows={r["image_id"]:r for r in csv.DictReader(open(D/"data.csv"))}
key={r["image_id"]:r for r in csv.DictReader(open(D/"key.csv"))}
dev=json.load(open(R/"shared/splits/lamella_split.json"))["dev"]
def load(i):
    r=rows[i]; a=tifffile.imread(D/r["image"]); a=(a[...,0] if a.ndim==3 else a).astype(np.float32)
    lo,hi=np.percentile(a,[1,99]); a=np.clip((a-lo)/(hi-lo),0,1)[::2,::2]
    L=np.stack([tifffile.imread(D/r["label_"+s])[::2,::2] for s in "ABCD"])
    return a,L,[key[i][s] for s in "ABCD"]
def scores(a,L):
    m=ndi.gaussian_filter(a,3); agree=(L==L[:1]).all(0); dis=~agree
    mu={k:(m[agree&(L[0]==k)].mean(),m[agree&(L[0]==k)].std()+1e-3) for k in range(5) if (agree&(L[0]==k)).sum()>50}
    fit=[]
    for l in L:
        s=[]
        for k in np.unique(l[dis]):
            p=dis&(l==k)
            if k in mu: s.append((-0.5*((m[p]-mu[k][0])/mu[k][1])**2-np.log(mu[k][1])))
        fit.append(float(np.concatenate(s).mean()))
    ag=[float(np.mean([(l==o).mean() for j,o in enumerate(L) if j!=i])*100) for i,l in enumerate(L)]
    pc=[]
    for l in L:
        lab,n=ndi.label(l==2); pc.append(int(n))
    return fit,ag,pc,mu,dis
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
a,L,who=load("img_0096"); f,g,p,mu,dis=scores(a,L); m=ndi.gaussian_filter(a,3)
names=["background","platinum","lamella","crack","vacuum"]
print(who,[round(x,2) for x in f],[round(x,2) for x in g],p); print({names[k]:(round(float(v[0]),2),round(float(v[1]),2)) for k,v in mu.items()})
print("disputed %",dis.mean()*100)
P=L[who.index("proofread")]
for i,w in enumerate(who):
    d=L[i]!=P; lab,n=ndi.label(d); 
    if n==0: continue
    sz=np.bincount(lab.ravel());sz[0]=0
    for b in np.argsort(sz)[::-1][:3]:
        r=lab==b; ys,xs=np.nonzero(r); print(w,"size",sz[b],"says",names[np.bincount(L[i][r]).argmax()],"proof",names[np.bincount(P[r]).argmax()],"bright",round(float(m[r].mean()),2),"y",ys.min(),ys.max(),"x",xs.min(),xs.max())
col=ListedColormap(["#00000000","#f2b134","#3aa0ff","#e5484d","#7a5cff"])
ly,lx=np.nonzero((L==2).any(0)|dis); y0,y1,x0,x1=0,205,max(lx.min()-30,0),lx.max()+30
fig,ax=plt.subplots(1,5,figsize=(17,5.6)); ax[0].imshow(a[y0:y1,x0:x1],cmap="gray"); ax[0].set_title("Raw image\n\n\n",fontsize=12)
order=[who.index("proofread")]+[who.index(x) for x in ("model_1","model_2","model_3")]
for j,i in enumerate(order):
    ax[j+1].imshow(a[y0:y1,x0:x1],cmap="gray"); ax[j+1].imshow(L[i][y0:y1,x0:x1],cmap=col,vmin=0,vmax=4,alpha=.5,interpolation="nearest")
    ax[j+1].set_title(("Human-corrected" if j==0 else "Model "+who[i][-1])+f"\nImage fit: {f[i]:.2f}\nPieces: {p[i]}\nAgreement: {g[i]:.2f}%",fontsize=12)
for x in ax:x.axis("off")
import matplotlib.patches as mp
fig.legend(handles=[mp.Patch(color=c,alpha=.7,label=n) for c,n in [("#f2b134","platinum"),("#3aa0ff","lamella"),("#e5484d","crack")]],loc="lower center",ncol=4,fontsize=12,frameon=False)
plt.tight_layout(rect=(0,.07,1,1)); plt.savefig(Path(__file__).with_name("techniques_img0096.png"),dpi=90)
