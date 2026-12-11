import numpy as np, sys
sys.argv=['x']
sys.path.insert(0,'/tmp/rv_t6viky/scratch')
import s
for p in (50,10):
    r=[s.replicate(p,np.random.default_rng([1,p,i,9])) for i in range(200)]
    d=np.array([x[0] for x in r]); print(p,d.mean(),d.std(ddof=1),d.min(),(d<=0.5).mean(), np.median([x[1] for x in r]), "oracle lam",1/0.15**2*1)
