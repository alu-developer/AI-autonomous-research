import sys, numpy as np
from scipy import stats
sys.path.insert(0,'/tmp/sc/adj_A/d2')
import study
src=open('/tmp/sc/adj_A/d2/study.py').read()
print("seed expr in code:", [l.strip() for l in src.splitlines() if 'default_rng' in l])
# replicate as coded: identical
print([study.replicate(np.random.default_rng([20261203,1]))[0] for _ in range(3)])
for noise in [0.05,0.1,0.2,0.3]:
    study.NOISE=noise
    out=np.array([study.replicate(np.random.default_rng([555,r,3])) for r in range(30)])
    d=out[:,0]; m=d.mean(); se=d.std(ddof=1)/np.sqrt(30); q=stats.t.ppf(0.9875,29)
    print(noise, out[:,1].mean().round(4), out[:,2].mean().round(4), round(m,4), round(m-q*se,4), round(m+q*se,4))
