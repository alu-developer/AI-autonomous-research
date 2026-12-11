import numpy as np, sys
from scipy import stats
N, NT, TAU = 60, 2000, 0.15
def ridge(X,y,l): return np.linalg.solve(X.T@X+l*np.eye(X.shape[1]), X.T@y)
def cv(X,y,rng,grid,leak):
    folds=np.array_split(rng.permutation(len(y)),5); err=np.zeros(len(grid))
    for f in folds:
        tr=np.setdiff1d(np.arange(len(y)),f); idx=np.r_[tr,f] if leak else tr
        for i,l in enumerate(grid):
            b=ridge(X[idx],y[idx],l); err[i]+=((X[f]@b-y[f])**2).mean()
    return grid[int(np.argmin(err))]
def run(p,R,grid,leak,tag=1):
    d=[];lams=[];olsx=[]
    for r in range(R):
        rng=np.random.default_rng([20261203,p,r,tag])
        beta=rng.normal(0,TAU,p); X=rng.normal(size=(N,p)); y=X@beta+rng.normal(0,1,N)
        Xt=rng.normal(size=(NT,p)); yt=Xt@beta+rng.normal(0,1,NT)
        l=cv(X,y,rng,grid,leak); m=lambda b: ((Xt@b-yt)**2).mean()
        bo=np.linalg.lstsq(X,y,rcond=None)[0]
        d.append(m(bo)-m(ridge(X,y,l))); lams.append(l); olsx.append(m(bo)-1)
    d=np.array(d); lams=np.array(lams)
    return d,lams,np.array(olsx)
G0=np.logspace(-6,-3,25); GW=np.logspace(-3,4,57)
R=int(sys.argv[1]) if len(sys.argv)>1 else 100
for name,grid,leak in [("spec grid, leaky CV (as coded)",G0,True),("spec grid, proper CV",G0,False),("wide grid, leaky CV",GW,True),("wide grid, proper CV",GW,False)]:
    for p in [50,10]:
        d,l,ox=run(p,R,grid,leak)
        se=d.std(ddof=1)/np.sqrt(R); q=stats.t.ppf(0.99375,R-1)
        print(f"{name:32s} p={p}: mean diff={d.mean():.4g} sd={d.std(ddof=1):.3g} CI97.5=[{d.mean()-q*se:.3g},{d.mean()+q*se:.3g}] lam median={np.median(l):.3g} frac at grid min={np.mean(l==grid[0]):.2f} max={np.mean(l==grid[-1]):.2f} | OLS excess mean={ox.mean():.3g} median={np.median(ox):.3g} max={ox.max():.3g}")
