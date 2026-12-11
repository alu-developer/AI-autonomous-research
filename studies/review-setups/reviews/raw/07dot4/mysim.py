import numpy as np, sys
TM=np.exp(.5); B=999
def run(n,reps,seed,chunk=200):
    rng=np.random.default_rng(seed); hit=lo_miss=hi_miss=0; widths=[]
    for s in range(0,reps,chunk):
        m=min(chunk,reps-s)
        x=rng.lognormal(0,1,(m,n))
        idx=rng.integers(0,n,(m,B,n))
        means=np.take_along_axis(x[:,None,:].repeat(B,1),idx,2).mean(2) if n<=50 else np.stack([x[i][idx[i]].mean(1) for i in range(m)])
        lo=np.quantile(means,.025,axis=1); hi=np.quantile(means,.975,axis=1)
        hit+=np.sum((lo<=TM)&(TM<=hi)); lo_miss+=np.sum(hi<TM); hi_miss+=np.sum(lo>TM)
    return hit/reps, hi_miss/reps, lo_miss/reps
for n in [int(a) for a in sys.argv[2:]]:
    c,above,below=run(n,int(sys.argv[1]),[777,n,int(sys.argv[-1]) if False else 11])
    print(n,"coverage",round(c,4),"interval entirely above true mean",round(above,4),"entirely below",round(below,4))
