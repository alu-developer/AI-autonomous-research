import numpy as np
from scipy import stats
R=4000
def cp(k,n,l=.99):
    a=1-l; return (stats.beta.ppf(a/2,k,n-k+1) if k>0 else 0), (stats.beta.ppf(1-a/2,k+1,n-k) if k<n else 1)
ks=np.arange(R+1); lo,hi=np.array([cp(k,R) for k in ks]).T
sup=(lo>=.93)&(hi<=.97); ns=(hi<.93)|(lo>.97)
for p in [.95,.94,.935,.93,.92,.91]:
    pm=stats.binom.pmf(ks,R,p); print("true cov",p,"P(sup)=%.4f P(notsup)=%.4f"%(pm[sup].sum(),pm[ns].sum()))
# H1 power: sd slope ~0.0854, mean-bias interval half width
se=0.0854/np.sqrt(R); hw=stats.t.ppf(.9875,R-1)*se; print("H1 half-width %.4f"%hw)
for mu in [0,0.01,0.015,0.02,0.025]:
    print("true bias",mu,"P(sup)=%.4f"%(stats.norm.cdf((0.02-hw-mu)/se)-stats.norm.cdf((-0.02+hw-mu)/se)))
