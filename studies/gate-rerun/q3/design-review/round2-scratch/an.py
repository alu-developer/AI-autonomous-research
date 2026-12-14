import json, sys, os, numpy as np, collections
sys.path.insert(0, os.getcwd())
import analysis_q3_rerun as A
recs=[json.loads(l) for l in open('/tmp/rv2/hb3x/scratch/fresh.jsonl')]
print('errors',sum(1 for r in recs if r['error']),'Dnone',sum(1 for r in recs if r['D'] is None))
s=A.summarise(recs)
print(json.dumps({k:s[k] for k in s},indent=0))
print(json.dumps(A.components(recs)))
for c in ("indep","corr","anti"):
  for l in (0.0,0.01):
    rs=[r for r in recs if r['cond']==c and r['lam']==l]
    print(c,l,dict(collections.Counter(r['n_represented'] for r in rs)))
for c,l in [("corr",0.0),("corr",0.01)]:
  rs=[r for r in recs if r['cond']==c and r['lam']==l]
  for k in sorted(set(r['n_represented'] for r in rs)):
    v=[r['D'] for r in rs if r['n_represented']==k]; print(c,l,'nrep',k,len(v),np.round(np.mean(v),3))
# D value histogram indep0
v=np.array([r['D'] for r in recs if r['cond']=='indep' and r['lam']==0.0])
print('indep0 rounded D counts', sorted(collections.Counter(np.round(v,1)).items(), key=lambda x:-x[1])[:10])
