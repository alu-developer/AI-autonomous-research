"""d5: CV-ridge vs OLS vs null vs oracle ridge, using packet functions; seeds end in 3."""
import sys, numpy as np
from scipy import stats
sys.path.insert(0,'/tmp/sc/adj_B/d5'); import study as s
def rep(p,tau,rng):
    beta=rng.normal(0,tau,p); X=rng.normal(size=(60,p)); y=X@beta+rng.normal(0,1,60)
    Xt=rng.normal(size=(2000,p)); yt=Xt@beta+rng.normal(0,1,2000); lam=s.cv_lambda(X,y,rng)
    mse=lambda b: float(((Xt@b-yt)**2).mean()); o=mse(s.ols(X,y))
    orc=s.ridge(X,y,1/tau**2) if tau>0 else np.zeros(p)
    return o-mse(s.ridge(X,y,lam)), o-mse(np.zeros(p)), mse(s.ridge(X,y,lam))-mse(orc), o, lam
R=300; q=stats.t.ppf(.9875,R-1); res={}
for p,tau in [(50,.15),(10,.15),(50,0.0),(10,.15*np.sqrt(5))]:
    a=np.array([rep(p,tau,np.random.default_rng([20261210,p,int(tau*1000),r,3])) for r in range(R)]); res[(p,tau)]=a
    f=lambda v:"%.3f [%.3f,%.3f]"%(v.mean(),v.mean()-q*v.std(ddof=1)/np.sqrt(R),v.mean()+q*v.std(ddof=1)/np.sqrt(R))
    print("p",p,"tau %.3f"%tau,"OLS-ridgeCV",f(a[:,0]),"OLS-null",f(a[:,1]),"CVregret",f(a[:,2]),"OLS mse %.3f"%a[:,3].mean(),"frac>0.5 %.3f"%(a[:,0]>0.5).mean(),"lam@max %.2f"%(a[:,4]==1e4).mean(),"sd %.2f"%a[:,0].std())
a,b=res[(50,.15)][:,0],res[(10,.15)][:,0]; d=a.mean()-b.mean(); se=np.sqrt(a.var(ddof=1)/R+b.var(ddof=1)/R); print("H2 diff %.3f lower %.3f"%(d,d-stats.norm.ppf(.9875)*se))
n0=res[(50,.15)][:,1]; nb=res[(10,.15)][:,1]; d=n0.mean()-nb.mean(); se=np.sqrt(n0.var(ddof=1)/R+nb.var(ddof=1)/R); print("null predictor H2 lower %.3f"%(d-stats.norm.ppf(.9875)*se))
print("theory OLS mse p50",1+50/9,"p10",1+10/49)
