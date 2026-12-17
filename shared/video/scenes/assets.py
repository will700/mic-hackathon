# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pillow", "scikit-image", "qrcode"]
# ///
"""The pictures for scenes.html, from real data: one dev image, its four masks, and what judge v7 says about them.
usage: uv run assets.py OUT [IMAGE]     (needs data/fibsem; the two 3D films need workspaces/will/video/beauty.py first)"""
import sys,csv,json,pathlib,subprocess,shutil,numpy as np,tifffile;from PIL import Image;from scipy import ndimage as N
REPO=pathlib.Path(__file__).resolve().parents[3];sys.path.insert(0,str(REPO/'shared/app'));from mask_inbox.judge.v7 import judge
OUT=pathlib.Path(sys.argv[1]);OUT.mkdir(parents=True,exist_ok=True);I=sys.argv[2] if len(sys.argv)>2 else 'img_0094';D=REPO/'data/fibsem'
assert I in json.load(open(REPO/'shared/splits/lamella_split.json'))['dev'],'dev images only'
R,K=({r['image_id']:r for r in csv.DictReader(open(D/f))}[I] for f in('data.csv','key.csv'))
im=tifffile.imread(D/R['image']);m=[tifffile.imread(D/R['label_'+k]) for k in 'ABCD'];t=[K[k] for k in 'ABCD'].index('proofread')
a=im.astype(float);lo,hi=np.percentile(a,(.5,99.7));g=np.stack([((a-lo)/(hi-lo)).clip(0,1)*255]*3,-1)
COL={1:(245,166,35),2:(46,158,79),3:(229,56,59),4:(242,210,27)}
def paint(x,where=None,al=.45):
    f=g.copy()
    for c,v in COL.items():
        s=(x==c)&(True if where is None else where);f[s]=f[s]*(1-al)+np.array(v)*al
    return f
def save(f,n): Image.fromarray(np.asarray(f).clip(0,255).astype('uint8')).save(OUT/(n+'.jpg'),quality=93)
save(g,'raw')
for k,x in zip('ABCD',m): save(paint(x),'m'+k)
apart=np.any([x!=m[0] for x in m],0);same=paint(m[0],~apart);save(same,'same')
ring=N.binary_dilation(apart,iterations=2);f=same.copy();f[ring]=f[ring]*.12+np.array((232,33,39))*.88;save(f,'apart')
o=judge(im,m,'lamella');rank=[int(i) for i in np.argsort([x['rank_score'] for x in o['masks']])[::-1]];wrong=[float((x!=m[t]).mean()*100) for x in m]
mp=np.asarray(o['masks'][rank[0]]['map'],float);f=g.copy();s=((mp-.5)/.5).clip(0,1);on=mp>.5;f[on]=f[on]*.15+(np.array((255,150,140))*(1-s[on])[:,None]+np.array((200,16,28))*s[on][:,None])*.85;save(f,'map')
worst=rank[-1];d=m[worst]!=m[t];f=paint(m[worst]);save(f,'worst');f[N.binary_dilation(d,iterations=1)]=(232,33,39);save(f,'diff')
# what each model got wrong, on the plain image
for n,i in enumerate([i for i in range(4) if i!=t]): f=g.copy();f[N.binary_dilation(m[i]!=m[t],iterations=2)]=(232,33,39);save(f,f'e{n}')
# a piece of each material, from the middle of where all masks agree
for n,c in enumerate((2,1,4,0)):
    q=N.distance_transform_edt(np.pad((m[0]==c)&~apart&((c!=0)|(N.gaussian_filter(g[...,0],4)>70)),1))[1:-1,1:-1];y,x=np.unravel_index(q.argmax(),q.shape);h=int(max(14,min(q[y,x]*.7,60)));y=min(max(y,h),im.shape[0]-h);x=min(max(x,int(1.5*h)),im.shape[1]-int(1.5*h));save(Image.fromarray(g[y-h:y+h,x-int(1.5*h):x+int(1.5*h)].astype('uint8')).resize((720,480),Image.LANCZOS),f'p{n}')
fit=[x['pillars']['image_fit']['score'] for x in o['masks']]
w,k=N.label(N.binary_dilation(m[worst]!=m[t],iterations=3));z=np.bincount(w.ravel());z[0]=0;spot=[int(v.mean()) for v in np.where(w==z.argmax())][::-1]
# the second best mask, and where it differs from the best one
sec=int(np.argsort(wrong)[1]);d2=m[sec]!=m[t];f=paint(m[sec]);save(f,'second');f[N.binary_dilation(d2,iterations=1)]=(232,33,39);save(f,'second_diff');w2,_=N.label(N.binary_dilation(d2,iterations=3));z2=np.bincount(w2.ravel());z2[0]=0;spot2=[int(v.mean()) for v in np.where(w2==z2.argmax())][::-1]
import qrcode;q=qrcode.QRCode(border=0,box_size=12);q.add_data('https://try-grounded.vercel.app');q.make(fit=True);q.make_image(fill_color='#1a1a18',back_color='white').save(OUT/'qr.png')
l,n=N.label(N.binary_dilation(apart,iterations=6));z=np.bincount(l.ravel());z[0]=0;y,x=np.where(l==z.argmax());box=[int(x.min()),int(y.min()),int(x.max()),int(y.max())]
pair=np.mean([(m[i]==m[j]).mean() for i in range(4) for j in range(i)])*100
json.dump(dict(image=I,size=im.shape[::-1],rank=rank,true=[int(i) for i in np.argsort(wrong)],wrong=wrong,corrected=t,verdict=o['verdict'],worst=worst,box=box,fit=fit,spot=spot,second=sec,spot2=spot2,differ2=float(d2.mean()*100),pair=pair,differ=float(d.mean()*100)),open(OUT/'scene.json','w'))
print(open(OUT/'scene.json').read())
for n in('vesicles','placenta'):
    v=REPO/f'data/_work/video/beauty_{n}_page.mp4'
    if v.exists(): shutil.rmtree(OUT/n,ignore_errors=True);(OUT/n).mkdir();subprocess.run(['ffmpeg','-v','error','-y','-i',v,'-vf','fps=30','-q:v','3',OUT/n/'%03d.jpg'],check=True)
for n in('inter.woff2','logo.svg'): shutil.copy(REPO/'shared/app/mask_inbox/web'/n,OUT/n)
