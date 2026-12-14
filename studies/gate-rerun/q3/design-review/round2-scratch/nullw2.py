import json, numpy as np
recs=[json.loads(l) for l in open('/tmp/rv2/hb3x/scratch/fresh.jsonl')]
g=lambda c,l: np.array([r['D'] for r in recs if r['cond']==c and r['lam']==l])
rng=np.random.default_rng(11); t=(0.0125/3,1-0.0125/3)
def ci(x,B=4000):
    b=x[rng.integers(0,len(x),(B,len(x)))].mean(1); return np.quantile(b,t)
for name,v,n in [("anti0",g('anti',0.0),100),("corr0",g('corr',0.0),100)]:
    v0=v-v.mean(); fp=0; R=1000
    for k in range(R):
        lo,hi=ci(rng.choice(v0,n)); fp+= (lo>0) or (hi<0)
    print(name,'null-world decisive rate %.3f (nominal 0.0083)'%(fp/R), 'skew %.2f'%(((v0/v0.std())**3).mean()))
v=g('indep',0.0); v0=v-v.mean()
for bias in [0,0.03,0.05,0.08]:
    ex=0
    for k in range(300):
        lo,hi=ci(rng.choice(v0+bias,600),2000); ex+= not(lo<0<hi)
    print('indep0 bias',bias,'"interval excludes 0" rate at n=600: %.2f'%(ex/300))
print('sd indep0 %.3f, 99.17%% half-width n=600 ~ %.3f'%(v.std(ddof=1), 2.638*v.std(ddof=1)/600**.5))
