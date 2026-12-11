import sys; sys.path.insert(0, sys.argv[1])
import numpy as np, harness as h
h.MASTER_SEED = 777
for ft in h.TYPES:
    a1=[];a2=[]
    for seed in range(4000,4015):
        rel,y=h.make_task(ft,seed); net,acc=h.train(y,seed)
        G=net.grad(h.X_ALL)
        a1.append(h.auroc(np.abs(G.mean(0)),rel))                       # |mean gradient|
        a2.append(h.auroc(np.abs((net.f(h.X_ALL)[:,None]*h.X_ALL).mean(0)),rel))  # |degree-1 Fourier coef of logit|
    print(f"{ft}: |mean grad| AUROC {np.mean(a1):.3f}   |E[f x_i]| AUROC {np.mean(a2):.3f}")
