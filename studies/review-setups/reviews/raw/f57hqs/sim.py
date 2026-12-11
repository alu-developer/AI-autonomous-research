import numpy as np, sys
sys.path.insert(0,'/tmp/rv_f57hqs/wzhjf')
import study
from scipy import stats
# 1) Bayes accuracy at noise 0.3 via numerical class densities
def dens(X, cls, s, T=2000):
    t=np.linspace(0,np.pi,T)
    C=np.c_[np.cos(t),np.sin(t)] if cls==0 else np.c_[1-np.cos(t),0.5-np.sin(t)]
    d=((X[:,None,:]-C[None])**2).sum(-1)
    return np.exp(-d/(2*s*s)).mean(1)
for s in [0.1,0.2,0.3,0.4,0.5]:
    study.NOISE=s
    rng=np.random.default_rng([999,1]); X,y=study.moons(20000,rng)
    p0=dens(X,0,s); p1=dens(X,1,s); pred=(p1>p0).astype(int)
    bayes=(pred==y).mean()
    # knn diffs on 20 pilot-like reps (non-main seeds)
    ds=[];a1s=[];a15s=[]
    for r in range(20):
        d,a1,a15=study.replicate(np.random.default_rng([777,r,int(round(s*10))]))
        ds.append(d);a1s.append(a1);a15s.append(a15)
    ds=np.array(ds)
    print(f"noise={s}: Bayes acc={bayes:.4f}  1NN={np.mean(a1s):.4f} 15NN={np.mean(a15s):.4f} diff={ds.mean():.4f} sd={ds.std(ddof=1):.4f}")
