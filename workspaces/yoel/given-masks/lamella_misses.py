# /// script
# dependencies=["numpy","tifffile","imagecodecs"]
# ///
import csv,json,numpy as np,tifffile,collections
from concurrent.futures import ProcessPoolExecutor
D='data/fibsem/';sp=json.load(open('shared/splits/lamella_split.json'));DEV=sorted(sp['dev']);CL={i:c for c in sp['clusters'] for i in c['ids']}
rows={r['image_id']:r for r in csv.DictReader(open(D+'data.csv'))};key={r['image_id']:r for r in csv.DictReader(open(D+'key.csv'))}
S=json.load(open('workspaces/will/sweep-lamella/scores.json'))
def one(i):
    pm=np.random.default_rng(int(i[4:])*7919+13).permutation(4);sl=np.array(list('ABCD'))[pm];ro=np.array([key[i][s] for s in sl])
    L=[tifffile.imread(D+rows[i]['label_'+s]) for s in sl];p=list(ro).index('proofread')
    return i,list(ro),[float((l!=L[p]).mean()) for l in L],p
if __name__=='__main__':
    with ProcessPoolExecutor(6) as ex: Z=list(ex.map(one,DEV))
    win=collections.Counter();bits=collections.defaultdict(list);seq=collections.defaultdict(list);gap=[];loss=[];pk=[]
    for i,ro,e,p in Z:
        s=np.array(S['energy_l1'][i],float);k=int(s.argmax());win[ro[k]]+=1;h=k==p;bits[CL[i]['bits']].append(h);seq[CL[i]['cluster_id']].append(h)
        near=min(x for j,x in enumerate(e) if j!=p);gap.append((near,h));loss.append(e[k])
        pk.append(e[k]>0.0044)
    print(win);print({b:(len(v),round(np.mean(v),3)) for b,v in bits.items()})
    r=[np.mean(v) for v in seq.values()];print('sequences: all right',sum(x==1 for x in r),'all wrong',sum(x==0 for x in r),'mixed',sum(0<x<1 for x in r),'of',len(r))
    g=np.array(gap);q=np.quantile(g[:,0],[0,.25,.5,.75,1]);print('closest model mask differs from the corrected one by',q)
    for a,b in zip(q,q[1:]): m=(g[:,0]>=a)&(g[:,0]<=b);print(f'  {a:.4%} to {b:.4%}: {g[m,1].mean():.0%} ({m.sum()})')
    l=np.array(loss);print('wrong picks: median pixels wrong',np.median(l[l>0]),'mean over all',l.mean(),'share over 1% wrong',(l>.01).mean()); 
    allm=np.array([x for _,ro,e,p in Z for j,x in enumerate(e) if j!=p]);print('random model mask mean wrong',allm.mean())
    T={t:np.array([np.argmax(S[t][i])==p for i,_,_,p in Z]) for t in S}
    miss=~T['energy_l1'];c=np.array([CL[i]['cluster_id'] for i,*_ in Z]);w=np.array([1/(c==k).sum() for k in c])
    print('on energy_l1 misses, others right (per image, per seq):',sorted([(round(v[miss].mean(),2),round((v[miss]*w[miss]).sum()/w[miss].sum(),2),t) for t,v in T.items()],reverse=True)[:8], miss.sum())
