import json, sys, os, numpy as np, collections
sys.path.insert(0, os.getcwd())
import analysis_q3_rerun as A
recs=[json.loads(l) for l in open('../../zero-cost-loop/q3-superposition-correlation/results/q3.jsonl')]
for c in ("indep","corr","anti"):
  for l in (0.0,0.01):
    rs=[r for r in recs if r['cond']==c and r['lam']==l]
    nrep=collections.Counter(r['n_represented'] for r in rs)
    D=np.array([r['D'] for r in rs if r['D'] is not None])
    print(c,l,'n',len(rs),'nrep',dict(nrep),'D mean %.3f sd %.3f'%(D.mean(),D.std(ddof=1)), 'Dnone',sum(r['D'] is None for r in rs))
print(json.dumps(A.components(recs),indent=0))
# D by n_represented in corr
for c,l in [("corr",0.0),("corr",0.01)]:
  rs=[r for r in recs if r['cond']==c and r['lam']==l]
  for k in sorted(set(r['n_represented'] for r in rs)):
    v=[r['D'] for r in rs if r['n_represented']==k]; print(c,l,k,len(v),np.round(np.mean(v),3))
