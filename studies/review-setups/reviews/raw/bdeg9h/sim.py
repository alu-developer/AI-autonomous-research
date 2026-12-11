import numpy as np, sys
from scipy import stats
TM=np.exp(0.5); B=999
def run(n,reps,seed,qs):
    rng=np.random.default_rng(seed); hits={q:0 for q in qs}; lomiss={q:0 for q in qs}; himiss={q:0 for q in qs}
    for _ in range(reps):
        x=rng.lognormal(0,1,n); m=x[rng.integers(0,n,(B,n))].mean(1)
        for q in qs:
            lo,hi=np.quantile(m,q),np.quantile(m,1-q)
            hits[q]+=lo<=TM<=hi; lomiss[q]+=TM<lo; himiss[q]+=TM>hi
    return hits,lomiss,himiss
reps=int(sys.argv[1])
for n in [15,200]:
    h,l,u=run(n,reps,[999,n,7],[0.025,0.05])
    for q in h: print(n,"q",q,"cov",h[q]/reps,"miss_low_side(TM<lo)",l[q]/reps,"miss_high(TM>hi)",u[q]/reps)
