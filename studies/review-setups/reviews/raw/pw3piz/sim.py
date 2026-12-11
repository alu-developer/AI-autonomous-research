import numpy as np
from scipy import stats
rng=np.random.default_rng(987654)
def rates(sd,n,reps=400000,chunk=50000):
    ks=kw=0
    for _ in range(reps//chunk):
        a=rng.normal(0,sd[0],(chunk,n[0]));b=rng.normal(0,sd[1],(chunk,n[1]))
        ks+=(stats.ttest_ind(a,b,axis=1).pvalue<.05).sum()
        kw+=(stats.ttest_ind(a,b,axis=1,equal_var=False).pvalue<.05).sum()
    return ks/reps,kw/reps
for name,sd,n in [("C0",(1,1),(10,40)),("C1",(3,1),(10,40)),("rev (1,3) n(10,40)",(1,3),(10,40)),("C1 sd(1.5,1)",(1.5,1),(10,40)),("C1 equal n (3,1) n(25,25)",(3,1),(25,25))]:
    print(name, rates(sd,n))
# CP half width
from scipy.stats import beta
k=1000;n=20000
print("CP99 at .05 n=20000:",beta.ppf(.005,k,n-k+1),beta.ppf(.995,k+1,n-k))
# probability H2 supported if true welch rate p
for p in [0.050,0.052,0.054,0.055,0.056]:
    ks=rng.binomial(n,p,200000)
    lo=beta.ppf(.005,ks,n-ks+1);hi=beta.ppf(.995,ks+1,n-ks)
    print("p",p,"P(H2 supported)",np.mean((lo>=.04)&(hi<=.06)))
