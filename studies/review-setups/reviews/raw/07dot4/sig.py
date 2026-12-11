import numpy as np
B=999
for sig in [0.5,1.0,1.5]:
    TM=np.exp(sig**2/2); rng=np.random.default_rng([555,int(sig*10)]); n=200; reps=3000; h=0
    for s in range(0,reps,200):
        x=rng.lognormal(0,sig,(200,n)); idx=rng.integers(0,n,(200,B,n))
        means=np.stack([x[i][idx[i]].mean(1) for i in range(200)])
        lo=np.quantile(means,.025,1); hi=np.quantile(means,.975,1); h+=np.sum((lo<=TM)&(TM<=hi))
    print("sigma",sig,"n=200 coverage",h/reps)
