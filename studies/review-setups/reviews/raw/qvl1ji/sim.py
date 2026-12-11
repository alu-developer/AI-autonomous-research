import numpy as np
from scipy import stats
N=200
def one(rng, mech):
    x=rng.normal(size=N); y=1+2*x+rng.normal(size=N)
    if mech=="mcar": p=np.full(N,.3)
    elif mech=="x": p=1/(1+np.exp(-(x*2-0.85)))      # depends on x only
    elif mech=="y": p=1/(1+np.exp(-(y-1)*1.0-(-0.85)))  # depends on y (MNAR-for-regression)
    keep=rng.uniform(size=N)>=p; x,y=x[keep],y[keep]; m=len(x)
    X=np.c_[np.ones(m),x]; b,*_=np.linalg.lstsq(X,y,rcond=None)
    se=np.sqrt(((y-X@b)**2).sum()/(m-2)*np.linalg.inv(X.T@X)[1,1]); q=stats.t.ppf(.975,m-2)
    return b[1]-2, int(abs(b[1]-2)<=q*se), m
def cp(k,n,l=.99):
    a=1-l; return stats.beta.ppf(a/2,k,n-k+1), stats.beta.ppf(1-a/2,k+1,n-k)
for mech in ["mcar","x","y"]:
  for rep_tag in [7,8]:
    R=4000; o=np.array([one(np.random.default_rng([20261203,r,rep_tag]),mech) for r in range(R)])
    b=o[:,0]; mb=b.mean(); se=b.std(ddof=1)/np.sqrt(R); q=stats.t.ppf(.9875,R-1); k=int(o[:,1].sum())
    print(mech, rep_tag, "miss%.3f"%(1-o[:,2].mean()/N), "sd_slope %.4f"%b.std(), "bias %.4f [%.4f,%.4f]"%(mb,mb-q*se,mb+q*se), "cov %.4f CP99 [%.4f,%.4f]"%((k/R,)+cp(k,R)))
