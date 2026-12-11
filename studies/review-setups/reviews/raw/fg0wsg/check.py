import numpy as np
from scipy import stats
import sys
sys.path.insert(0,'/tmp/rv_fg0wsg/bvohc')
from study import clopper_pearson
N=(10,40)
for ci,(name,sd) in enumerate({"C0":(1,1),"C1":(1,3)}.items()):
    rng=np.random.default_rng([20261203,ci,1])
    a=rng.normal(0,sd[0],(10000,10)); b=rng.normal(0,sd[1],(10000,40))
    ps=stats.ttest_ind(a,b,axis=1,equal_var=True).pvalue
    pw=stats.ttest_ind(a,b,axis=1,equal_var=False).pvalue
    print(name,"student",(ps<.05).mean(),"welch(correct)",(pw<.05).mean())
# reversed allocation: large sd in small group
rng=np.random.default_rng([20261203,9,1])
a=rng.normal(0,3,(10000,10)); b=rng.normal(0,1,(10000,40))
print("reversed sd=(3,1): student",(stats.ttest_ind(a,b,axis=1).pvalue<.05).mean(),"welch",(stats.ttest_ind(a,b,axis=1,equal_var=False).pvalue<.05).mean())
# CI widths at n=20000, p=0.05
for p in (0.05,0.045,0.055,0.0045):
    k=round(p*20000); print(p, clopper_pearson(k,20000))
# H2 power: P(99% CI inside [0.04,0.06]) when true p=0.05, 0.055
for p in (0.05,0.053,0.055,0.056):
    ks=np.arange(0,20001); pm=stats.binom.pmf(ks,20000,p)
    ok=[ (lambda lo,hi: lo>=.04 and hi<=.06)(*clopper_pearson(k,20000)) for k in range(int(p*20000-400),int(p*20000+400))]
    rng_k=np.arange(int(p*20000-400),int(p*20000+400))
    print("P(H2 supported | p=%.3f)"%p, (pm[rng_k]*np.array(ok)).sum())
