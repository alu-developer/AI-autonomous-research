import json, sys, time, numpy as np, harness as h
from multiprocessing import Pool
def job(a):
    cond, lam, seed = a
    W, b, loss = h.train(cond, lam, seed); D, n = h.placement_statistic(W)
    return dict(cond=cond, lam=lam, seed=seed, D=D, n=n, loss=loss, W=W.tolist(), b=b.tolist())
if __name__ == "__main__":
    t=time.time()
    jobs=[(c,l,s) for c in h.CONDS for l in (0.0,0.01) for s in range(1000,1030)]
    with Pool(4) as p: res=p.map(job, jobs)
    json.dump(res, open("pilot.json","w")); print("time", time.time()-t)
