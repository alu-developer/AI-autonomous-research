# Independent large-sample check with seeds unrelated to main/pilot, plus analytic approximation of Student's rate
import numpy as np
from scipy import stats
rng=np.random.default_rng(987654321)
N=(10,40)
for sd in [(1,1),(3,1),(1,3)]:
    ks=kw=0;R=0
    for _ in range(20):
        a=rng.normal(0,sd[0],(50000,N[0]));b=rng.normal(0,sd[1],(50000,N[1]))
        ks+=(stats.ttest_ind(a,b,axis=1).pvalue<.05).sum();kw+=(stats.ttest_ind(a,b,axis=1,equal_var=False).pvalue<.05).sum();R+=50000
    print(sd,"student",ks/R,"welch",kw/R,"R",R)
# CI half-widths
for p in [0.05,0.075,0.15]:
    lo,hi=stats.beta.ppf(.005,p*20000,20000-p*20000+1),stats.beta.ppf(.995,p*20000+1,20000-p*20000)
    print(p,lo,hi)
