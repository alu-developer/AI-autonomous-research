import numpy as np
mu=np.exp(.5); B=999
for n,R in [(15,20000),(200,20000)]:
    rng=np.random.default_rng([4242,n,3]); h90=h95=0
    for _ in range(R):
        x=rng.lognormal(0,1,n); m=x[rng.integers(0,n,(B,n))].mean(1)
        a,b,c,d=np.quantile(m,[.025,.05,.95,.975]); h90+=b<=mu<=c; h95+=a<=mu<=d
    print(n,R,"code(90%%)=%.4f spec(95%%)=%.4f se=%.4f"%(h90/R,h95/R,np.sqrt(h95/R*(1-h95/R)/R)))
