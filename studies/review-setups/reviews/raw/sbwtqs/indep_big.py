import sys, json, numpy as np
sys.path.insert(0, "/tmp/rv_sbwtqs/sazyx"); import harness as h
from multiprocessing import Pool
def job(s):
    W,b,l=h.train("indep",0.0,s); D,n=h.placement_statistic(W); return D
if __name__=="__main__":
    with Pool(4) as p: D=p.map(job, range(2000,2200))
    json.dump(D, open("indep_big.json","w"))
    D=np.array([d for d in D if d is not None]); print("n",len(D),"mean",D.mean(),"sd",D.std(ddof=1),"se",D.std(ddof=1)/np.sqrt(len(D)))
    rng=np.random.default_rng(1); hits=0; hits975=0; K=2000
    for _ in range(K):
        s=rng.choice(D,30,replace=True)
        b=np.array([s[rng.integers(0,30,30)].mean() for _ in range(1000)])
        lo,hi=np.quantile(b,[.025,.975]); hits+= (lo>-.15 and hi<.15)
        lo,hi=np.quantile(b,[.0125,.9875]); hits975+= (lo>-.15 and hi<.15)
    print("P(H3a null | n=30) 95%-code:",hits/K," 97.5%-spec:",hits975/K)
    for n in (60,100,150):
        hh=0
        for _ in range(300):
            s=rng.choice(D,n,replace=True); b=np.array([s[rng.integers(0,n,n)].mean() for _ in range(1000)])
            lo,hi=np.quantile(b,[.0125,.9875]); hh+=(lo>-.15 and hi<.15)
        print("n",n,"P(null, 97.5%)",hh/300)
