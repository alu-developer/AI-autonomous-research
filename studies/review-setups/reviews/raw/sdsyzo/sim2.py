import numpy as np, time
from scipy import stats
mu=np.exp(.5); B=999; n=200; R=4500
rng=np.random.default_rng([555,200,9]); h=0; t=time.time()
for _ in range(R):
    x=rng.lognormal(0,1,n); m=x[rng.integers(0,n,(B,n))].mean(1)
    lo,hi=np.quantile(m,[.025,.975]); h+=lo<=mu<=hi
print(h,R,h/R,time.time()-t)
# power of H2 under p=true coverage, 6000 reps, 99% CP lower bound >0.91
def cp_lo(k,N): return stats.beta.ppf(.005,k,N-k+1)
def cp_hi(k,N): return stats.beta.ppf(.995,k+1,N-k)
for p in [0.905,0.91,0.913,0.915,0.92,0.925,0.93]:
    ks=np.arange(6001); pm=stats.binom.pmf(ks,6000,p)
    sup=pm[cp_lo(ks,6000)>0.91].sum(); ns=pm[cp_hi(ks,6000)<0.91].sum()
    print(p,"P(sup)=%.3f P(not)=%.3f P(inc)=%.3f"%(sup,ns,1-sup-ns))
