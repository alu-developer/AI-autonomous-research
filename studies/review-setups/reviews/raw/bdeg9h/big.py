import numpy as np
from scipy import stats
TM=np.exp(0.5); B=999; n=200; reps=30000
rng=np.random.default_rng([4242,200,9]); h25=h5=0
for _ in range(reps):
    x=rng.lognormal(0,1,n); m=x[rng.integers(0,n,(B,n))].mean(1)
    lo,hi=np.quantile(m,[0.025,0.975]); h25+=lo<=TM<=hi
    lo,hi=np.quantile(m,[0.05,0.95]); h5+=lo<=TM<=hi
for name,h in [("95% (spec)",h25),("90% (code)",h5)]:
    p=h/reps; print(name,"cov",round(p,4),"+-",round(1.96*np.sqrt(p*(1-p)/reps),4))
# power of H2 rule at R=6000, 99% CP, by simulation of binomial
def cp(k,N,a=0.01): return stats.beta.ppf(a/2,k,N-k+1), stats.beta.ppf(1-a/2,k+1,N-k)
r=np.random.default_rng(1)
for p in [h25/reps, h5/reps, 0.91,0.92,0.925]:
    ks=r.binomial(6000,p,20000); lo,hi=cp(ks,6000)
    print(f"p={p:.4f} P(supported)={np.mean(lo>0.91):.3f} P(not)={np.mean(hi<0.91):.3f} P(inconcl)={np.mean((lo<=0.91)&(hi>=0.91)):.3f} halfwidth~{(hi-lo).mean()/2:.4f}")
