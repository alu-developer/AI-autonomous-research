import numpy as np, sys
from scipy import stats
TM=np.exp(0.5); B=999
def run(n,R,seed):
    rng=np.random.default_rng([555,n,seed]); lo_miss=hi_miss=0; w=[]
    for _ in range(R):
        x=rng.lognormal(0,1,n); m=x[rng.integers(0,n,(B,n))].mean(1)
        lo,hi=np.quantile(m,[.025,.975])
        if TM<lo: lo_miss+=1
        elif TM>hi: hi_miss+=1
    return 1-(lo_miss+hi_miss)/R, lo_miss/R, hi_miss/R
for n in [15,50,100,200,400]:
    R=6000 if n in (15,200) else 3000
    c,l,h=run(n,R,int(sys.argv[1]))
    se=np.sqrt(c*(1-c)/R)
    print(f"n={n} R={R} cov={c:.4f} se={se:.4f} miss_low_side(true<lo)={l:.4f} miss_high_side(true>hi)={h:.4f}")
