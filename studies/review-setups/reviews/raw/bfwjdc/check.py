import numpy as np
from scipy import stats
rng=np.random.default_rng(999)
R=200000
for sd in [(1,1),(1,3),(3,1)]:
    a=rng.normal(0,sd[0],(R,10)); b=rng.normal(0,sd[1],(R,40))
    s=(stats.ttest_ind(a,b,axis=1,equal_var=True).pvalue<.05).mean()
    w=(stats.ttest_ind(a,b,axis=1,equal_var=False).pvalue<.05).mean()
    print(sd,"student",round(s,4),"welch",round(w,4))
# CI half-width at p=0.05, n=20000, 99% CP
def cp(k,n,l=.99):
    a=1-l; return stats.beta.ppf(a/2,k,n-k+1), stats.beta.ppf(1-a/2,k+1,n-k)
print("CP 99% n=20000 k=1000:",cp(1000,20000))
# power of H2: P(CI inside [.04,.06]) if true rate .05/.052/.055
for p in [.05,.052,.055,.057]:
    ks=np.arange(0,20001); pm=stats.binom.pmf(ks,20000,p)
    lo,hi=cp(ks,20000); ok=(lo>=.04)&(hi<=.06)
    print("H2 P(supported) at p=",p, round(pm[ok].sum(),4))
