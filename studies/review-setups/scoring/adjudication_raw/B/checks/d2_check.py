"""d2 checks: CC OLS under MCAR, x-dependent and y-dependent missingness; H2 rule operating characteristics. Seeds end in 3."""
import numpy as np, sys
from scipy import stats
sys.path.insert(0,'/tmp/sc/adj_B/d2')
N=200; R=4000
def one(rng, mech):
    x=rng.normal(size=N); y=1+2*x+rng.normal(size=N); u=rng.uniform(size=N)
    if mech=="mcar": keep=u>=0.3
    elif mech=="x": keep=u>=1/(1+np.exp(-(-1+1.5*x)))
    else: keep=u>=stats.norm.cdf(y-2.0)
    x,y=x[keep],y[keep]; m=len(x); X=np.c_[np.ones(m),x]; b=np.linalg.lstsq(X,y,rcond=None)[0]
    s2=((y-X@b)**2).sum()/(m-2); se=np.sqrt(s2*np.linalg.inv(X.T@X)[1,1])
    qt=stats.t.ppf(.975,m-2); qz=1.959964
    return b[1]-2, abs(b[1]-2)<=qt*se, abs(b[1]-2)<=qz*se, m
def cp(k,n,a=.01): return stats.beta.ppf(a/2,k,n-k+1), stats.beta.ppf(1-a/2,k+1,n-k)
for mech in ["mcar","x","y"]:
    o=np.array([one(np.random.default_rng([20261210,r,3]),mech) for r in range(R)])
    b=o[:,0]; q=stats.t.ppf(.9875,R-1); se=b.std(ddof=1)/np.sqrt(R)
    k=int(o[:,1].sum())
    print(mech,"miss %.3f"%(1-o[:,3].mean()/N),"bias %.4f [%.4f,%.4f]"%(b.mean(),b.mean()-q*se,b.mean()+q*se),"sd %.4f"%b.std(),"cov_t %.4f cp %s"%(k/R,np.round(cp(k,R),4)),"cov_z %.4f"%o[:,2].mean())
ks=[k for k in range(R+1) if cp(k,R)[0]>=.93 and cp(k,R)[1]<=.97]; print("H2 supported counts",ks[0],ks[-1])
for p in [.95,.94,.935,.93,.925,.92]:
    pk=stats.binom.pmf(np.arange(R+1),R,p); sup=sum(pk[k] for k in ks); ns=sum(pk[k] for k in range(R+1) if cp(k,R)[1]<.93)
    print("true cov",p,"P(sup) %.3f P(notsup) %.3f"%(sup,ns))
print("z vs t coverage at df 138:", 2*stats.t.cdf(1.959964,138)-1)
