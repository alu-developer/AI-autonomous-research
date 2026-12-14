import json, numpy as np
recs=[json.loads(l) for l in open('/tmp/ra/w8nd/packet/studies/gate-rerun/q3/results/q3_rerun.jsonl')]
pairs=[(0,1),(2,3),(4,5)]; allp=[(i,j) for i in range(6) for j in range(i+1,6)]
def D(W,mn):
    n=np.linalg.norm(W,axis=0); rep=n>mn; C=(W/n).T@(W/n)
    co=[C[i,j] for i,j in pairs if rep[i] and rep[j]]; ot=[C[i,j] for i,j in allp if (i,j) not in pairs and rep[i] and rep[j]]
    return np.mean(co)-np.mean(ot)
a=0.025/3; rng=np.random.default_rng(5)
for mn in [0.02,0.05,0.1,0.2]:
    x=np.array([D(np.array(r['W']),mn) for r in recs if r['cond']=='corr' and r['lam']==0.01]); y=np.array([D(np.array(r['W']),mn) for r in recs if r['cond']=='corr' and r['lam']==0.0])
    b=x[rng.integers(0,100,(10000,100))].mean(1)-y[rng.integers(0,100,(10000,100))].mean(1)
    print('thr',mn,'H2',round(x.mean()-y.mean(),3),np.round(np.quantile(b,[a/2,1-a/2]),3),'H1 mean',round(y.mean(),3))
for c in ['corr','indep','anti']:
  for l in [0.0,0.01]:
    n=np.concatenate([np.linalg.norm(np.array(r['W']),axis=0) for r in recs if r['cond']==c and r['lam']==l])
    print(c,l,'norm<0.02',(n<0.02).mean().round(3),'0.02-0.1',((n>=0.02)&(n<0.1)).mean().round(3),'0.1-0.3',((n>=0.1)&(n<0.3)).mean().round(3))
