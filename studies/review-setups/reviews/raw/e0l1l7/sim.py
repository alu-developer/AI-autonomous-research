import sys, numpy as np
sys.path.insert(0, "/tmp/rv_e0l1l7/xoeyc")
import study as S
from scipy import stats
def run(p, R, tag, tau=S.TAU):
    rows=[]
    for r in range(R):
        rng=np.random.default_rng([20261203,p,r,tag])
        beta=rng.normal(0,tau,p)
        X=rng.normal(size=(60,p)); y=X@beta+rng.normal(0,1,60)
        Xt=rng.normal(size=(2000,p)); yt=Xt@beta+rng.normal(0,1,2000)
        lam=S.cv_lambda(X,y,rng)
        m=lambda b: float(((Xt@b-yt)**2).mean())
        o=m(S.ols(X,y)); rd=m(S.ridge(X,y,lam)); z=m(np.zeros(p))
        lo=m(S.ridge(X,y,1/tau**2))
        rows.append((o,rd,z,lo,lam))
    return np.array(rows)
R=300; tag=int(sys.argv[1]) if len(sys.argv)>1 else 9
res={}
for p in [50,10]:
    a=run(p,R,tag); res[p]=a
    o,rd,z,lo,lam=a.T
    print(f"p={p}: mean OLS {o.mean():.3f}  ridgeCV {rd.mean():.3f}  zero {z.mean():.3f}  ridge(lam=1/tau^2) {lo.mean():.3f}")
    d=o-rd; print(f"  diff OLS-ridge mean {d.mean():.3f} sd {d.std(ddof=1):.3f} min {d.min():.3f} frac<0.5 {np.mean(d<0.5):.3f}; median {np.median(d):.3f}; max {d.max():.2f}")
    dz=o-z; print(f"  diff OLS-zero mean {dz.mean():.3f}  ; ridgeCV-zero mean {(rd-z).mean():.4f} frac ridge worse than zero {np.mean(rd>z):.2f}")
    print(f"  ratio OLS/ridge median {np.median(o/rd):.3f}; lambda at grid max {np.mean(lam==S.GRID[-1]):.2f}, at min {np.mean(lam==S.GRID[0]):.2f}, median lam {np.median(lam):.1f}")
d50=res[50][:,0]-res[50][:,1]; d10=res[10][:,0]-res[10][:,1]
print("H2 diff", d50.mean()-d10.mean())
z50=res[50][:,0]-res[50][:,2]; z10=res[10][:,0]-res[10][:,2]
q=stats.t.ppf(0.9875,R-1)
print("zero-predictor H1 lower bound", z50.mean()-q*z50.std(ddof=1)/np.sqrt(R))
se=np.sqrt(z50.var(ddof=1)/R+z10.var(ddof=1)/R); print("zero-predictor H2 lower bound", z50.mean()-z10.mean()-stats.norm.ppf(.9875)*se)
