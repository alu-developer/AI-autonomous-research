import numpy as np, sys
sys.path.insert(0,'/tmp/rv_f57hqs/wzhjf')
import study
from scipy import stats
q=stats.t.ppf(0.9875,99); res=[]
for s in range(100):
    d=np.array([study.replicate(np.random.default_rng([4242,s,r]))[0] for r in range(100)])
    m=d.mean(); se=d.std(ddof=1)/10; res.append((m,m-q*se,m+q*se))
r=np.array(res)
print("mean of means %.4f, sd of means %.4f; mean halfwidth %.4f"%(r[:,0].mean(),r[:,0].std(),(r[:,2]-r[:,1]).mean()/2))
print("P(supported)=",(r[:,1]>0.02).mean()," P(not)=",(r[:,2]<0.02).mean(), " min lower=%.4f"%r[:,1].min())
