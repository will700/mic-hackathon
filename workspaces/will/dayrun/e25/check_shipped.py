import sys, json; sys.path.insert(0,'workspaces/will/dayrun')
import numpy as np, pandas as pd, evaluate as E
Q=E.truth_table().set_index('mask_id'); G=json.load(open(f'{E.DW}/e22fix/given.json'))
for ds in ('vesicle','placenta'):
    a,b=[],[]
    for c,v in G.items():
        if v['ds']!=ds or 'order' not in v: continue
        q=pd.Series([Q.quality[k] for k in v['ids']])
        a.append(pd.Series(v['ref']).rank().corr(q.rank())); b.append(pd.Series(v['order']).rank().corr(q.rank()))
    print(ds, len(a), 'volumes: plain Dice', round(np.mean(a),3), ' order_value (shipped)', round(np.mean(b),3), ' better/worse', sum(np.array(b)>np.array(a)+1e-9), sum(np.array(b)<np.array(a)-1e-9))
