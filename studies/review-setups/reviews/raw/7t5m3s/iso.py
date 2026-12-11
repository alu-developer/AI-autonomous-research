import numpy as np
from scipy import stats
rng=np.random.default_rng(13579)
for N,sd in [((25,25),(3,1)),((10,40),(1.5,1)),((10,40),(1.2,1))]:
    a=rng.normal(0,sd[0],(400000,N[0]));b=rng.normal(0,sd[1],(400000,N[1]))
    print(N,sd,"student",(stats.ttest_ind(a,b,axis=1).pvalue<.05).mean(),"welch",(stats.ttest_ind(a,b,axis=1,equal_var=False).pvalue<.05).mean())
# probability that H2/H3 verdicts fail by chance at main n=20000
from scipy.stats import binom, beta
def inside(k,n=20000):
    lo=beta.ppf(.005,k,n-k+1);hi=beta.ppf(.995,k+1,n-k);return lo>=.04 and hi<=.06
ks=np.arange(600,1400);ok=np.array([inside(k) for k in ks])
print("k range passing",ks[ok].min()/20000,ks[ok].max()/20000)
for p in [0.0496,0.0505,0.0512,0.055]:
    print(p,"P(pass)",binom.pmf(ks[ok],20000,p).sum())
