import numpy as np, sys
sys.path.insert(0,'.')
import study
from scipy import stats
def run(noise, R=20, ntr=200, tag=1, k2=15):
    study.NOISE=noise
    out=[]
    for r in range(R):
        rng=np.random.default_rng([20261203,r,tag+10])  # pilot-only seeds, outside main
        Xtr,ytr=study.moons(ntr,rng); Xte,yte=study.moons(2000,rng)
        out.append((study.knn_acc(Xtr,ytr,Xte,yte,k2)-study.knn_acc(Xtr,ytr,Xte,yte,1),
                    study.knn_acc(Xtr,ytr,Xte,yte,1),study.knn_acc(Xtr,ytr,Xte,yte,k2)))
    o=np.array(out); d=o[:,0]
    return d.mean(), d.std(ddof=1), o[:,1].mean(), o[:,2].mean()
for nz in [0.05,0.1,0.2,0.3,0.4,0.5]:
    m,s,a1,a15=run(nz)
    q=stats.t.ppf(1-0.025/2,99); hw=q*s/np.sqrt(100)
    print(f"noise {nz}: diff {m:+.4f} sd {s:.4f} acc1 {a1:.4f} acc15 {a15:.4f} projected 97.5% half-width at R=100 {hw:.4f}")
