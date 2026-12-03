import sys; sys.path.insert(0,'/home/user/review-packets/q1'); import numpy as np, harness as h
m=h.MLPModel("D",1002); hist,pc=h.ground_truth_hist(m,n_log2=22,chunks=8,seed=1002)
delta=h.delta_for_p(hist,pc,1e-5); p=h.p_from_hist(hist,pc,delta)[0]
for name in ("ce_is","naive","gld"):
    v=[h.ESTIMATORS[name](m,delta,1<<14,np.random.default_rng([3,r])) for r in range(6)]
    print(name,"p=%.2e"%p,["%.1e"%x for x in v])
# ce_is final-round scale collapse
m2=h.MLPModel("D",1002); rng=np.random.default_rng(1)
import types
