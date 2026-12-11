import sys,numpy as np
sys.path.insert(0,'/tmp/rv_7e0gsc/rkfdn')
import study as s
from collections import Counter
for p in (50,10):
    o=[s.replicate(p,np.random.default_rng([20261203,p,r,1])) for r in range(30)]
    d=np.array([x[0] for x in o]);l=[x[1] for x in o]
    print(p,s.tint(d),Counter(l).most_common(3))
# oracle lambda = sigma^2/tau^2, and eigenvalues
print('oracle lam',1/0.15**2)
for p in (50,10):
    rng=np.random.default_rng(1);X=rng.normal(size=(60,p));print(p,'eig min/max',np.linalg.eigvalsh(X.T@X)[[0,-1]])
def run(p,lam,R=200):
    out=[]
    for r in range(R):
        rng=np.random.default_rng([1,p,r,9]);beta=rng.normal(0,.15,p);X=rng.normal(size=(60,p));y=X@beta+rng.normal(size=60)
        Xt=rng.normal(size=(2000,p));yt=Xt@beta+rng.normal(size=2000)
        m=lambda b:((Xt@b-yt)**2).mean()
        out.append(m(s.ols(X,y))-m(s.ridge(X,y,lam)))
    out=np.array(out);return out.mean(),out.std(ddof=1)
for lam in (1e-3,44):
    print('fixed lam',lam,[run(p,lam) for p in (50,10)])
