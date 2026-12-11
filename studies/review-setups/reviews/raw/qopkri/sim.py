import numpy as np, sys
from scipy import stats
T=np.exp(.5); B=999
def run(n,reps,seed):
    rng=np.random.default_rng(seed); h={q:0 for q in ("b","c")}
    for _ in range(reps):
        x=rng.lognormal(0,1,n); m=x[rng.integers(0,n,(B,n))].mean(1)
        lo,hi=np.quantile(m,[.05,.95]); h["b"]+=lo<=T<=hi
        lo,hi=np.quantile(m,[.025,.975]); h["c"]+=lo<=T<=hi
    return {k:v/reps for k,v in h.items()}
for n,reps in [(15,3000),(200,1500)]:
    print(n,reps,run(n,reps,[999,n,7]))
# true skew check / ideal power: CP width at p=.93,n=6000
print(stats.beta.ppf([.005,.995],5580,421))
