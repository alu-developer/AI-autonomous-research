import numpy as np
from scipy import stats
mu=np.exp(.5); B=999
def run(n,R,seed):
    rng=np.random.default_rng(seed); h={k:0 for k in ["90pct","95pct"]}
    for _ in range(R):
        x=rng.lognormal(0,1,n); m=x[rng.integers(0,n,(B,n))].mean(1)
        lo,hi=np.quantile(m,[.05,.95]); h["90pct"]+=lo<=mu<=hi
        lo,hi=np.quantile(m,[.025,.975]); h["95pct"]+=lo<=mu<=hi
    return {k:v/R for k,v in h.items()}
for n,R in [(15,3000),(200,1500)]:
    print(n,R,run(n,R,[999,n,7]))
