"""img_0121: proofread against the judge's pick (model_2). Image lines, Fourier pictures, and who follows the image better at each place."""
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import ndimage as ndi
import lines_test as T
v=T.v; img,m=v.load("img_0121"); c=T.crop(m); a=img[c].astype(np.float32)/255; P,K=m["proofread"][c],m["model_2"][c]
def E(l,s): return sum(np.hypot(*T.grad((l==q).astype(np.float32),s)) for q in np.unique(l))
def hit(l,s):
    g=T.grad(a,s); return sum(np.abs((T.grad((l==q).astype(np.float32),s)*g).sum(0)) for q in np.unique(l))
L=np.hypot(*T.grad(a,1)); win=np.outer(np.hanning(a.shape[0]),np.hanning(a.shape[1]))
F=lambda x: np.log(np.abs(np.fft.fftshift(np.fft.fft2((x-x.mean())*win)))+1e-3)
f,ax=plt.subplots(3,3,figsize=(17,15)); ax=ax.ravel()
def show(k,x,t,**q): ax[k].imshow(x,**q); ax[k].set_title(t,fontsize=13); ax[k].axis("off")
def lines(k):
    for q in (1,2,4):
        ax[k].contour(P==q,[.5],colors="deepskyblue",linewidths=1.3); ax[k].contour(K==q,[.5],colors="red",linewidths=1)
show(0,a,"Blue: proofread. Red: model_2, the pick",cmap="gray"); lines(0)
show(1,np.clip(L/np.percentile(L,99),0,1),"Lines in the image (brightness change)",cmap="gray")
d=np.zeros(a.shape+(3,))+a[...,None]*.6; d[P!=K]=(1,.2,.2); show(2,d,f"Where they differ: {(P!=K).sum():,} px")
fl,fp,fk=F(L),F(E(P,1)),F(E(K,1)); h,w=a.shape; z=(slice(h//2-120,h//2+120),slice(w//2-120,w//2+120))
for k,x,t in ((3,fl,"Fourier: image lines"),(4,fp,"Fourier: proofread borders"),(5,fk,"Fourier: model_2 borders")): show(k,x[z],t,cmap="magma")
for k,s in ((6,1),(7,4)):
    g=ndi.gaussian_filter(hit(P,s)-hit(K,s),4); q=np.percentile(np.abs(g),99.5); show(k,g,f"Edges blurred {s} px. Better fit: blue proofread, red model_2",cmap="RdBu",vmin=-q,vmax=q)
t=np.arange(36)*5
for l,n,col in ((L,"image lines","k"),(E(P,1),"proofread","deepskyblue"),(E(K,1),"model_2","red")):
    fy,fx=np.meshgrid(np.fft.fftfreq(h),np.fft.fftfreq(w),indexing="ij"); ax[8].plot(t,T.angle_mix(np.fft.fft2((l-l.mean())*win),fy,fx),color=col,label=n)
ax[8].set_yscale("log"); ax[8].legend(); ax[8].set_title("Mix of line directions (Fourier)",fontsize=13); ax[8].set_xlabel("degrees")
plt.tight_layout(); plt.savefig("img_0121_lines.png",dpi=75)
y=v.places("img_0121","model_2")
for n,(y0,y1,x0,x1) in y:
    q=(slice(max(y0-c[0].start-8,0),y1-c[0].start+8),slice(max(x0-c[1].start-8,0),x1-c[1].start+8))
    r=[]
    for s in (1,2,4):
        r.append("%d px: proofread %.4f, model_2 %.4f"%(s,hit(P,s)[q].sum()/E(P,s)[q].sum(),hit(K,s)[q].sum()/E(K,s)[q].sum()))
    print(n,"|"," | ".join(r))
