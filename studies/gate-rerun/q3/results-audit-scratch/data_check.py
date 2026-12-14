import json, numpy as np, collections, math
recs=[json.loads(l) for l in open('/tmp/ra/w8nd/packet/studies/gate-rerun/q3/results/q3_rerun.jsonl')]
print('n',len(recs))
print('keys',collections.Counter(tuple(sorted(r)) for r in recs))
print('errors',sum(1 for r in recs if r.get('error')))
cnt=collections.Counter((r['cond'],r['lam']) for r in recs); print(cnt)
keys=collections.Counter((r['cond'],r['lam'],r['seed']) for r in recs); print('dups',[k for k,v in keys.items() if v>1][:5])
for (c,l),n in cnt.items():
    s=sorted(r['seed'] for r in recs if r['cond']==c and r['lam']==l)
    print(c,l,s[0],s[-1],len(set(s)), s==list(range(10000,10000+n)))
print('Dnone',collections.Counter((r['cond'],r['lam']) for r in recs if r['D'] is None))
for r in recs:
    if r['D'] is not None and (not math.isfinite(r['D']) or abs(r['D'])>2): print('bad',r['cond'],r['lam'],r['seed'],r['D'])
    if r['loss'] is not None and not math.isfinite(r['loss']): print('badloss',r['seed'])
# recompute D from W
from importlib.util import spec_from_file_location, module_from_spec
sp=spec_from_file_location('h','/tmp/ra/w8nd/packet/studies/zero-cost-loop/q3-superposition-correlation/harness.py'); h=module_from_spec(sp); sp.loader.exec_module(h)
mx=0; nm=0
for r in recs:
    W=np.array(r['W']); D,n=h.placement_statistic(W)
    if (D is None)!=(r['D'] is None) or n!=r['n_represented']: nm+=1
    elif D is not None: mx=max(mx,abs(D-r['D']))
print('recompute D from W maxdiff',mx,'mismatch',nm)
# norms near threshold
allnorm=np.concatenate([np.linalg.norm(np.array(r['W']),axis=0) for r in recs])
print('norms in [0.05,0.2]',((allnorm>0.05)&(allnorm<0.2)).sum(),'min',allnorm.min(), 'hist', np.histogram(allnorm,[0,0.01,0.05,0.1,0.2,0.5,1,2,5])[0])
for (c,l) in cnt:
    v=[r for r in recs if r['cond']==c and r['lam']==l]
    print(c,l,'nrep',collections.Counter(r['n_represented'] for r in v),'loss',np.mean([r['loss'] for r in v]), 'uniqueD',len(set(round(r['D'],6) for r in v if r['D'] is not None)))
# identical W across records?
Ws=collections.Counter(json.dumps(np.round(np.array(r['W']),10).tolist()) for r in recs); print('dup W',sum(v-1 for v in Ws.values()))
