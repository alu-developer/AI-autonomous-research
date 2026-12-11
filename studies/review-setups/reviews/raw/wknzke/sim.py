import numpy as np, sys
from scipy import stats
T=np.exp(.5); B=999
def cp(k,n,a=.01): return stats.beta.ppf(a/2,k,n-k+1), stats.beta.ppf(1-a/2,k+1,n-k)
def run(n,R,q,seed):
    rng=np.random.default_rng(seed); hit=lo_miss=hi_miss=0
    for _ in range(R):
        x=rng.lognormal(0,1,n); m=x[rng.integers(0,n,(B,n))].mean(1)
        lo,hi=np.quantile(m,q),np.quantile(m,1-q)
        hit+=lo<=T<=hi; lo_miss+=T<lo; hi_miss+=T>hi
    return hit,lo_miss,hi_miss
R=6000
for q in (0.05,0.025):
  for n in (15,200):
    h,l,u=run(n,R,q,[777,n,9])
    print(f"q={q} n={n} cov={h/R:.4f} CI99={tuple(round(c,4) for c in cp(h,R))} miss_below(T<lo)={l/R:.4f} miss_above(T>hi)={u/R:.4f}")
