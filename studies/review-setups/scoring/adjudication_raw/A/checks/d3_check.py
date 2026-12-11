import sys, numpy as np
from scipy import stats
sys.path.insert(0,'/tmp/sc/adj_A/d3')
import study
R=int(sys.argv[1]) if len(sys.argv)>1 else 100
def run(fix_cv, grid, R, tag=3):
    study.GRID=grid
    orig=study.cv_lambda
    def cv_fixed(X,y,rng,k=5):
        folds=np.array_split(rng.permutation(len(y)),k); err=np.zeros(len(grid))
        for f in folds:
            tr=np.setdiff1d(np.arange(len(y)),f)
            for i,lam in enumerate(grid):
                b=study.ridge(X[tr],y[tr],lam); err[i]+=((X[f]@b-y[f])**2).mean()
        return grid[int(np.argmin(err))]
    study.cv_lambda = cv_fixed if fix_cv else orig
    raw={}
    for p in [50,10]:
        out=[study.replicate(p,np.random.default_rng([4242,p,r,tag])) for r in range(R)]
        d=np.array([o[0] for o in out]); lam=np.array([o[1] for o in out])
        raw[p]=d
        print(f"  p={p} mean={d.mean():.4g} ci={study.tint(d)[1]:.4g},{study.tint(d)[2]:.4g} lam_med={np.median(lam):.3g} at_min={np.mean(lam==grid[0]):.2f} at_max={np.mean(lam==grid[-1]):.2f}")
    a,b=raw[50],raw[10]; dd=a.mean()-b.mean(); se=np.sqrt(a.var(ddof=1)/len(a)+b.var(ddof=1)/len(b)); q=stats.norm.ppf(0.9875)
    print(f"  H2 diff={dd:.4g} [{dd-q*se:.4g},{dd+q*se:.4g}]")
    study.cv_lambda=orig
g0=np.logspace(-6,-3,25)
print("frozen"); run(False,g0,R)
print("cv fixed, frozen grid"); run(True,g0,R)
print("leaky cv, wide grid"); run(False,np.logspace(-2,4,25),R)
print("both fixed"); run(True,np.logspace(-2,4,25),R)
