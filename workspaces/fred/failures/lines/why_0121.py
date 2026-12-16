"""img_0121: where does the judge's pick (model_2) gain its lead over the proofread mask? Score difference per place, half resolution."""
import sys; sys.path.insert(0, "..")
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy import ndimage as ndi
import weights_test as T
v,J,Q=T.v,T.J,T.Q; i=sys.argv[1] if len(sys.argv)>1 else "img_0121"
img=J._prep_image(v.read(v.rows[i]["image"]),2); names=[v.key[i][s] for s in Q.slots(i)]
ms=[J._prep_mask(v.read(v.rows[i][f"label_{s}"]),2,False) for s in Q.slots(i)]
m3=ndi.gaussian_filter(img,3); sd=np.sqrt(np.maximum(ndi.gaussian_filter(img*img,3)-m3*m3,0))
F0=np.stack([m3,ndi.gaussian_filter(img,8),np.log(sd+1e-3)],-1).reshape(-1,3); F=(F0-F0.mean(0))/(F0.std(0)+1e-6)
L=np.stack([m.ravel() for m in ms],1).astype(int); agree=(L==L[:,:1]).all(1)
rng=np.random.default_rng(0); ll=np.full((len(F),5),-1e9)
for k in range(5):
    p=np.flatnonzero(agree&(L[:,0]==k))
    if len(p)<20: print("no model for",v.NAMES[k]); continue
    Z=F[rng.choice(p,min(4000,len(p)),replace=False)]; C=np.cov(Z.T)+1e-3*np.eye(3); d=F-Z.mean(0)
    ll[:,k]=-.5*(np.einsum("ij,ij->i",d@np.linalg.inv(C),d)+np.linalg.slogdet(C)[1])
    print(v.NAMES[k],"n",len(p),"mean grey",img.ravel()[p].mean().round(3),"features",Z.mean(0).round(2),"sd",Z.std(0).round(2))
lp=ll-np.logaddexp.reduce(ll,axis=1,keepdims=True)
P,K=ms[names.index("proofread")],ms[names.index("model_2")]
e=lambda m:((m!=np.roll(m,1,0))|(m!=np.roll(m,1,1))).astype(float)
take=lambda m:np.take_along_axis(lp,m.ravel()[:,None].astype(int),1)[:,0].reshape(img.shape)
fit=take(K)-take(P); bor=-(e(K)-e(P)); print("pick lead: fit",fit.sum().round(),"border",bor.sum(),"total",(fit+bor).sum().round())
lab,n=ndi.label(ndi.binary_dilation(K!=P,iterations=2)); o=[]
for q in range(1,n+1):
    z=lab==q; ys,xs=np.nonzero(z); dd=z&(K!=P)
    a=np.bincount(P[dd]*5+K[dd],minlength=25); top=[(f"{v.NAMES[t//5]}>{v.NAMES[t%5]}",int(a[t]),round(float(fit[dd&(P*5+K==t)].sum()))) for t in np.argsort(-a)[:3] if a[t]]
    o.append((round(float(fit[z].sum())),float(bor[z].sum()),(ys.min()*2,ys.max()*2,xs.min()*2,xs.max()*2),top))
for r in sorted(o,key=lambda r:-abs(r[0]))[:9]: print(r)
print("by kind (proofread>pick: px, pick gains):"); D=P!=K
for t in np.unique((P*5+K)[D]): z=D&(P*5+K==t); print(" ",v.NAMES[t//5],">",v.NAMES[t%5],int(z.sum()),round(float(fit[z].sum())), "biggest 1% of pixels give",round(float(np.sort(fit[z])[::-1][:max(1,z.sum()//100)].sum())))
d=lambda l:ndi.distance_transform_edt(l)
