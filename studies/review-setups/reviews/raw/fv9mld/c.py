import sys; sys.path.insert(0,'/tmp/rv_fv9mld/yhutv')
import numpy as np
from study import *
# 1 code as written, pilot seed
o=np.array([replicate(np.random.default_rng([20261203,1])) for r in range(20)])
print("as written: unique diffs",np.unique(o[:,0]),"sd",o[:,0].std(ddof=1))
# fixed seeds
for noise in (0.05,0.2,0.3):
    import study; study.NOISE=noise
    o=np.array([study.replicate(np.random.default_rng([20261203,r,1])) for r in range(20)])
    d=o[:,0]; print(noise,"a1",o[:,1].mean().round(4),"a15",o[:,2].mean().round(4),"diff",d.mean().round(4),"sd",d.std(ddof=1).round(4),"frac|d|<=0",(d<=0).mean())
