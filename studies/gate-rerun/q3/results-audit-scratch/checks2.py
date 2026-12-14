import json, numpy as np, collections
recs=[json.loads(l) for l in open('/tmp/ra/w8nd/packet/studies/gate-rerun/q3/results/q3_rerun.jsonl')]
pairs=[(0,1),(2,3),(4,5)]; allp=[(i,j) for i in range(6) for j in range(i+1,6)]
def D(W,mn,cp=pairs):
    n=np.linalg.norm(W,axis=0); rep=n>mn; C=(W/n).T@(W/n)
    co=[C[i,j] for i,j in cp if rep[i] and rep[j]]; ot=[C[i,j] for i,j in allp if (i,j) not in cp and rep[i] and rep[j]]
    if not co or not ot: return None
    return np.mean(co)-np.mean(ot)
# threshold sensitivity
for mn in [0.02,0.05,0.1,0.2,0.3]:
    out=[]
    for c,l in [('indep',0.0),('corr',0.0),('corr',0.01),('anti',0.0)]:
        v=[D(np.array(r['W']),mn) for r in recs if r['cond']==c and r['lam']==l]; nn=sum(x is None for x in v); v=[x for x in v if x is not None]
        out.append(f"{c}{l}:{np.mean(v):.3f}(none {nn})")
    print(mn,out)
# norms within 0.08-0.125 of threshold
alln=np.concatenate([np.linalg.norm(np.array(r['W']),axis=0) for r in recs]); print('norms in (0.08,0.125):',((alln>0.08)&(alln<0.125)).sum(),'of',len(alln))
# symmetry identity on real indep W
from itertools import permutations
import random
def matchings(s):
    if not s: yield []; return
    a=s[0]
    for k in range(1,len(s)):
        b=s[k]; rest=s[1:k]+s[k+1:]
        for m in matchings(rest): yield [(a,b)]+m
M=list(matchings(list(range(6)))); print('n matchings',len(M))
mx=0; ranks=[]
for r in recs:
    if r['cond']!='indep' or r['lam']!=0.0: continue
    W=np.array(r['W']); vals=[D(W,0.1,[tuple(sorted(p)) for p in m]) for m in M]
    vals=[v for v in vals if v is not None]; mx=max(mx,abs(np.mean(vals)))
print('max |mean over 15 matchings| indep0', mx)
# placebo pairing on corr: use a non-co-active matching, D should be negative
plac=[(0,2),(1,4),(3,5)]
for c,l in [('corr',0.0),('corr',0.01)]:
    v=[D(np.array(r['W']),0.1,plac) for r in recs if r['cond']==c and r['lam']==l]; print('placebo',c,l,np.mean([x for x in v if x is not None]))
# ceiling share: how many 'ceil' models have fewer than 3 co-pairs represented
for c,l in [('corr',0.0),('corr',0.01)]:
    k=collections.Counter()
    for r in recs:
        if r['cond']!=c or r['lam']!=l: continue
        W=np.array(r['W']); n=np.linalg.norm(W,axis=0); rep=n>0.1; C=(W/n).T@(W/n)
        co=[C[i,j] for i,j in pairs if rep[i] and rep[j]]
        k[(len(co), min(co)>=0.999)]+=1
    print('ceil by #copairs',c,l,dict(k))
# D distribution discreteness for corr
for c,l in [('corr',0.0),('corr',0.01),('anti',0.0)]:
    v=np.array([r['D'] for r in recs if r['cond']==c and r['lam']==l]); print(c,l,'quantiles',np.round(np.quantile(v,[0,.1,.25,.5,.75,.9,1]),3), 'skew', float(((v-v.mean())**3).mean()/v.std()**3))
# loss by cond and D vs loss in corr0
for c,l in [('corr',0.0),('corr',0.01)]:
    v=[(r['loss'],r['D'],r['n_represented']) for r in recs if r['cond']==c and r['lam']==l]; a=np.array(v)
    print(c,l,'corr(loss,D)',np.corrcoef(a[:,0],a[:,1])[0,1], 'loss by nrep', {k:round(a[a[:,2]==k,0].mean(),4) for k in set(a[:,2])})
