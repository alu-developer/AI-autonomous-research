import numpy as np
from scipy import stats
N,B=200,2.0
def one(rng,mech):
    x=rng.normal(size=N); y=1+B*x+rng.normal(size=N)
    u=rng.uniform(size=N)
    if mech=="mcar": p=np.full(N,0.3)
    elif mech=="x": p=stats.norm.cdf(x-0.52)   # depends on x (MNAR for x), ~30%
    elif mech=="y": p=stats.norm.cdf((y-1)/np.sqrt(5)*1.0-0.6)  # depends on outcome
    elif mech=="ylarge": p=(y>np.quantile(y,0.7)).astype(float)
    keep=u>=p; x,y=x[keep],y[keep]; m=len(x)
    X=np.c_[np.ones(m),x]; b=np.linalg.lstsq(X,y,rcond=None)[0]
    s2=((y-X@b)**2).sum()/(m-2); se=np.sqrt(s2*np.linalg.inv(X.T@X)[1,1]); q=stats.t.ppf(.975,m-2)
    return b[1]-B, b[1]-q*se<=B<=b[1]+q*se, 1-m/N
def run(mech,R=4000,seed=999):
    o=np.array([one(np.random.default_rng([seed,r]),mech) for r in range(R)])
    bias=o[:,0]; se=bias.std(ddof=1)/np.sqrt(R); q=stats.t.ppf(.9875,R-1)
    k=int(o[:,1].sum()); a=.01
    lo=stats.beta.ppf(a/2,k,R-k+1); hi=stats.beta.ppf(1-a/2,k+1,R-k)
    print(f"{mech:7s} miss={o[:,2].mean():.3f} bias={bias.mean():+.4f} CI=[{bias.mean()-q*se:+.4f},{bias.mean()+q*se:+.4f}] sd(slope)={bias.std():.4f} cov={k/R:.4f} CP99=[{lo:.4f},{hi:.4f}]")
for m in ["mcar","x","y","ylarge"]: run(m)
# analytic: power of H2 for true coverage values
R=4000
for c in [0.92,0.925,0.93,0.935,0.94,0.95]:
    rng=np.random.default_rng(1); ks=rng.binomial(R,c,20000)
    lo=stats.beta.ppf(.005,ks,R-ks+1); hi=stats.beta.ppf(.995,ks+1,R-ks)
    print(f"true cov {c}: P(supported)={np.mean((lo>=.93)&(hi<=.97)):.3f} P(not)={np.mean((hi<.93)|(lo>.97)):.3f}")
