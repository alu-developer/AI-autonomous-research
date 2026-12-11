import numpy as np, sys
sys.path.insert(0,'/tmp/rv_b19fzm/izdga')
import study
from scipy import stats
# Bayes accuracy at noise 0.3
def bayes_acc(noise, n=20000, seed=1):
    rng=np.random.default_rng([999,seed])
    study.NOISE=noise
    X,y=study.moons(n,rng)
    tg=np.linspace(0,np.pi,2000)
    C0=np.c_[np.cos(tg),np.sin(tg)]; C1=np.c_[1-np.cos(tg),0.5-np.sin(tg)]
    def dens(C):
        out=np.zeros(n)
        for i in range(0,n,2000):
            d=((X[i:i+2000,None,:]-C[None])**2).sum(-1)
            out[i:i+2000]=np.exp(-d/(2*noise**2)).mean(1)
        return out
    p=(dens(C1)>dens(C0)).astype(int)
    return (p==y).mean()
for nz in [0.05,0.1,0.2,0.3]:
    study.NOISE=nz
    R=40
    out=np.array([study.replicate(np.random.default_rng([555,r,int(nz*100)])) for r in range(R)])
    d=out[:,0]
    print(f"noise {nz}: bayes {bayes_acc(nz):.4f} acc1 {out[:,1].mean():.4f} acc15 {out[:,2].mean():.4f} diff {d.mean():.4f} sd {d.std(ddof=1):.4f}")
