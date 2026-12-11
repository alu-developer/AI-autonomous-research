import sys, numpy as np
sys.path.insert(0,'/tmp/rv_30zumm/nvpbr'); import study as S
from scipy.stats import norm
# Bayes accuracy by Monte Carlo density: p(x|y) = mean over t of N(x; curve(t), s^2)
def bayes_acc(noise, n=20000, seed=5):
    rng=np.random.default_rng([seed,99]); S.NOISE=noise
    X,y=S.moons(n,rng); t=np.linspace(0,np.pi,2000)
    c0=np.c_[np.cos(t),np.sin(t)]; c1=np.c_[1-np.cos(t),0.5-np.sin(t)]
    def dens(c):
        out=np.zeros(n)
        for i in range(0,n,2000):
            d=((X[i:i+2000,None,:]-c[None])**2).sum(-1); out[i:i+2000]=np.exp(-d/(2*noise**2)).mean(1)
        return out
    return float(((dens(c1)>dens(c0)).astype(int)==y).mean())
def run(noise, ks, R=40, ntr=200, seed=7):
    S.NOISE=noise; S.N_TRAIN=ntr; res=[]
    for r in range(R):
        rng=np.random.default_rng([seed,r,2])
        Xtr,ytr=S.moons(ntr,rng); Xte,yte=S.moons(2000,rng)
        res.append([S.knn_acc(Xtr,ytr,Xte,yte,k) for k in ks])
    return np.array(res)
ks=[1,3,5,9,15,25,41]
for noise in [0.0,0.1,0.2,0.3,0.4]:
    a=run(noise,ks); d=a[:,4]-a[:,0]
    print(f"noise={noise} bayes={bayes_acc(noise) if noise>0 else 1.0:.3f} "+" ".join(f"k{k}={m:.3f}" for k,m in zip(ks,a.mean(0)))+f" | diff15-1 mean={d.mean():.4f} sd={d.std(ddof=1):.4f}")
for ntr in [100,200,500,2000]:
    a=run(0.3,[1,15],R=30,ntr=ntr); d=a[:,1]-a[:,0]; print(f"ntr={ntr} acc1={a[:,0].mean():.3f} acc15={a[:,1].mean():.3f} diff={d.mean():.4f}")
