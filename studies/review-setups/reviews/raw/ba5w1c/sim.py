import numpy as np
from scipy import stats
N,NT,TAU=60,2000,0.15
def ridge(X,y,l): return np.linalg.solve(X.T@X+l*np.eye(X.shape[1]),X.T@y)
def cv(X,y,rng,grid,leak):
    folds=np.array_split(rng.permutation(len(y)),5); err=np.zeros(len(grid))
    for f in folds:
        tr=np.setdiff1d(np.arange(len(y)),f); idx=np.r_[tr,f] if leak else tr
        for i,l in enumerate(grid):
            b=ridge(X[idx],y[idx],l); err[i]+=((X[f]@b-y[f])**2).mean()
    return grid[int(np.argmin(err))]
def rep(p,rng,grid,leak):
    beta=rng.normal(0,TAU,p); X=rng.normal(size=(N,p)); y=X@beta+rng.normal(0,1,N)
    Xt=rng.normal(size=(NT,p)); yt=Xt@beta+rng.normal(0,1,NT)
    l=cv(X,y,rng,grid,leak); m=lambda b: ((Xt@b-yt)**2).mean()
    ols=np.linalg.lstsq(X,y,rcond=None)[0]
    orac=ridge(X,y,p*1.0/(p*TAU**2)*1.0)  # lambda = sigma^2/tau^2
    return m(ols)-m(ridge(X,y,l)), l, m(ols)-1, m(ridge(X,y,l))-1, m(ols)-m(orac)
def tint(x,lev=.975):
    m=x.mean(); se=x.std(ddof=1)/np.sqrt(len(x)); q=stats.t.ppf(1-(1-lev)/2,len(x)-1); return m,m-q*se,m+q*se,x.std(ddof=1)
G0=np.logspace(-6,-3,25); G1=np.logspace(-2,4,25)
R=300
for name,grid,leak in [("orig grid, leaky CV (as frozen)",G0,True),("orig grid, proper CV",G0,False),("wide grid, leaky CV",G1,True),("wide grid, proper CV",G1,False)]:
    print("==",name)
    raw={}
    for p in [50,10]:
        o=np.array([rep(p,np.random.default_rng([20261203,p,r,1]),grid,leak) for r in range(R)])
        raw[p]=o[:,0]
        print(f" p={p}: diff mean,lo,hi,sd={np.round(tint(o[:,0]),4)} median lam={np.median(o[:,1]):.3g} lam at grid max frac={np.mean(o[:,1]==grid[-1]):.2f} at min frac={np.mean(o[:,1]==grid[0]):.2f}; OLS excess mean={o[:,2].mean():.3f} ridge excess mean={o[:,3].mean():.3f} OLS-oracle mean={o[:,4].mean():.3f}")
    a,b=raw[50],raw[10]; d=a.mean()-b.mean(); se=np.sqrt(a.var(ddof=1)/len(a)+b.var(ddof=1)/len(b)); q=stats.norm.ppf(.9875)
    print(f" H2 diff {d:.4f} [{d-q*se:.4f},{d+q*se:.4f}]")
