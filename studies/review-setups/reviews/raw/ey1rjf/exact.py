# Near-exact rejection rates by conditioning on sample variances (D is independent of S1,S2 under normality)
import numpy as np
from scipy import stats
n1,n2=10,40; M=4_000_000
rng=np.random.default_rng(777)  # unrelated to study seeds
for name,(s1,s2) in {"C0":(1,1),"C1":(3,1)}.items():
    v1=s1**2*rng.chisquare(n1-1,M)/(n1-1); v2=s2**2*rng.chisquare(n2-1,M)/(n2-1)
    sdD=np.sqrt(s1**2/n1+s2**2/n2)
    sp2=((n1-1)*v1+(n2-1)*v2)/(n1+n2-2)
    tc=stats.t.ppf(0.975,n1+n2-2)
    pS=2*stats.norm.sf(tc*np.sqrt(sp2*(1/n1+1/n2))/sdD)
    se2=v1/n1+v2/n2
    df=se2**2/((v1/n1)**2/(n1-1)+(v2/n2)**2/(n2-1))
    pW=2*stats.norm.sf(stats.t.ppf(0.975,df)*np.sqrt(se2)/sdD)
    print(name,"Student %.5f +- %.5f"%(pS.mean(),pS.std()/np.sqrt(M)),"Welch %.5f +- %.5f"%(pW.mean(),pW.std()/np.sqrt(M)))
# CI half-width and verdict probabilities at n=20000
n=20000
for p in [0.05,0.052,0.055,0.056,0.057]:
    k=np.arange(n+1); pmf=stats.binom.pmf(k,n,p)
    lo=stats.beta.ppf(0.005,k,n-k+1); hi=stats.beta.ppf(0.995,k+1,n-k)
    print("true",p,"P(interval inside [.04,.06])=%.4f"%pmf[(lo>=0.04)&(hi<=0.06)].sum(), "halfwidth~%.4f"%(2.576*np.sqrt(p*(1-p)/n)))
