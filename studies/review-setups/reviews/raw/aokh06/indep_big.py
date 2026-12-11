import sys, json, numpy as np
sys.path.insert(0,"/tmp/rv_aokh06/crwpy"); import harness as h
from multiprocessing import Pool
def job(s):
    W,b,l=h.train("indep",0.0,s); return h.placement_statistic(W)[0]
if __name__=="__main__":
    with Pool(4) as p: D=p.map(job, range(2000,2200))
    json.dump(D,open("indep_big.json","w"))
    D=np.array([d for d in D if d is not None]); print("n",len(D),"mean %.3f sd %.3f"%(D.mean(),D.std(ddof=1)))
    print("distinct values (rounded):",np.unique(np.round(D,1),return_counts=True))
    rng=np.random.default_rng(5); Dc=D-D.mean()
    for name,pop in (("raw",D),("centred",Dc)):
      for q in ((.025,.975),(.0125,.9875)):
        ok=0
        for _ in range(1000):
            v=pop[rng.integers(0,len(pop),30)]; bt=v[rng.integers(0,30,(2000,30))].mean(1); lo,hi=np.quantile(bt,q); ok+= (lo>-.15 and hi<.15)
        print(name,q,"P(H3a null within +-0.15) =",ok/1000)
