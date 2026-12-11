import numpy as np, sys
sys.path.insert(0,'/tmp/rv_f57hqs/wzhjf')
import study
for n in [50,200,1000]:
    study.N_TRAIN=n
    accs={k:[] for k in [1,3,5,15,31]}
    for r in range(15):
        rng=np.random.default_rng([555,n,r]); Xtr,ytr=study.moons(n,rng); Xte,yte=study.moons(2000,rng)
        for k in accs: accs[k].append(study.knn_acc(Xtr,ytr,Xte,yte,k))
    print(n, {k:round(np.mean(v),4) for k,v in accs.items()})
