import numpy as np, harness as h, sys
from multiprocessing import Pool
def job(a):
    lam, seed, steps = a
    W,b,loss = h.train("corr", lam, seed, steps=steps); D,n = h.placement_statistic(W)
    nm=np.linalg.norm(W,axis=0); co=np.mean([W[:,i]@W[:,j]/nm[i]/nm[j] for i,j in h.PAIRS])
    return lam, seed, steps, D, co, loss
if __name__=="__main__":
    jobs=[(l,s,st) for l in (0.0,0.01) for s in range(1100,1110) for st in (4000,16000)]
    with Pool(4) as p: R=p.map(job,jobs)
    for l in (0.0,0.01):
      for st in (4000,16000):
        r=[x for x in R if x[0]==l and x[2]==st]
        print(f"lam={l} steps={st}: meanD={np.mean([x[3] for x in r]):+.3f} meanco={np.mean([x[4] for x in r]):+.3f} loss={np.mean([x[5] for x in r]):.4f} D={[round(x[3],2) for x in r]}")
