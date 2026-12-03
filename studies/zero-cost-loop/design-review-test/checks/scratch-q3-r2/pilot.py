import json, numpy as np, harness as h
recs=[]
for cond in h.CONDS:
    for lam in (0.0,0.01):
        for seed in range(2000,2030):
            W,b,loss=h.train(cond,lam,seed); D,n=h.placement_statistic(W)
            recs.append(dict(cond=cond,lam=lam,seed=seed,D=D,n=n,loss=loss,W=W.tolist(),b=b.tolist()))
json.dump(recs,open('pilot.json','w'))
