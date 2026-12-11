import numpy as np
T=np.exp(.5)
rng=np.random.default_rng([999,7,7])
for n,R in [(15,2000),(200,1000)]:
    h=0
    for _ in range(R):
        x=rng.lognormal(0,1,n);m=x[rng.integers(0,n,(999,n))].mean(1);lo,hi=np.quantile(m,[.025,.975]);h+=lo<=T<=hi
    p=h/R;print(n,p,"se",(p*(1-p)/R)**.5)
