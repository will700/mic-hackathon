"""Where a person would draw on img_0130: around the part that model_2 calls lamella and the two other masks call background. Prints points in image pixels."""
import sys,json,numpy as np,tifffile; from scipy import ndimage as N
m=[tifffile.imread(f'{sys.argv[1]}/masks/model_{i}/img_0130.tif') for i in(1,2,3)]
d=(m[1]==2)&(m[0]==0)&(m[2]==0); l,_=N.label(N.binary_closing(d,iterations=3)); k=np.argmax(np.bincount(l.ravel())[1:])+1; r=N.binary_fill_holes(l==k)
xs=np.where(r.any(0))[0]; a,b=int(xs[0]),int(xs[-1]); top=[]
for x in range(a,b+1,4):
    y=np.where(m[2][:,x]==2)[0]; top.append((x,(y[0] if len(y) else np.where(r[:,x])[0][-1]+1)-1))
y=N.gaussian_filter1d(N.median_filter(np.array([p[1] for p in top],float),5),1.2); rng=np.random.default_rng(1); j=N.gaussian_filter1d(rng.normal(size=len(y)),2)*1.2
k=next((i for i in range(len(y)//2,len(y)-1) if y[i+1]-y[i]>5),len(y)-1); end=top[k][0]
k=next((i for i in range(len(y)//2,len(y)-1) if y[i+1]-y[i]>5),len(y)-1)
# The app goes by what fills most of the outline, so it has to stay close to the mistake: along the true edge, then back around the green, by hand
low=[(float(p[0]),float(v+w)) for p,v,w in zip(top,y,j) if p[0]>=693][:k+1]; low=[q for q in low if q[0]<=top[k][0]]
hand=np.array([low[-1],(992,12),(975,4),(900,5),(820,3),(766,5),(752,18),(738,38),(716,46),(706,70),(694,92),(690,110),(693,124)],float)
t=np.linspace(0,len(hand)-1,75); up=N.gaussian_filter1d(np.array([np.interp(t,range(len(hand)),hand[:,i]) for i in(0,1)]),2.2,axis=1,mode='nearest').T[1:]
print(json.dumps({'size':m[0].shape[::-1],'points':low+[list(map(float,q)) for q in up]}))
