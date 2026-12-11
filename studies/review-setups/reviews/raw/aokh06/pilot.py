import sys, json, time, numpy as np
sys.path.insert(0, "/tmp/rv_aokh06/crwpy")
import harness as h
from multiprocessing import Pool
def job(a):
    cond, lam, seed = a
    W, b, loss = h.train(cond, lam, seed)
    D, n = h.placement_statistic(W)
    return dict(cond=cond, lam=lam, seed=seed, D=D, n=n, loss=loss, W=W.tolist(), b=b.tolist())
if __name__ == "__main__":
    t=time.time(); print(job(("corr",0.0,1000))["D"], time.time()-t, flush=True)
    jobs=[(c,l,s) for c in h.CONDS for l in (0.0,0.01) for s in range(1000,1030)]
    with Pool(4) as p, open("pilot.jsonl","w") as f:
        for r in p.imap_unordered(job, jobs): f.write(json.dumps(r)+"\n"); f.flush()
    print("done", time.time()-t)
