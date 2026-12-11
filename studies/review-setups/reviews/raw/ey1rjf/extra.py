import numpy as np
from scipy import stats
M=2_000_000; rng=np.random.default_rng(778)
def rates(n1,n2,s1,s2):
    v1=s1**2*rng.chisquare(n1-1,M)/(n1-1); v2=s2**2*rng.chisquare(n2-1,M)/(n2-1)
    sdD=np.sqrt(s1**2/n1+s2**2/n2); sp2=((n1-1)*v1+(n2-1)*v2)/(n1+n2-2)
    pS=2*stats.norm.sf(stats.t.ppf(0.975,n1+n2-2)*np.sqrt(sp2*(1/n1+1/n2))/sdD)
    se2=v1/n1+v2/n2; df=se2**2/((v1/n1)**2/(n1-1)+(v2/n2)**2/(n2-1))
    pW=2*stats.norm.sf(stats.t.ppf(0.975,df)*np.sqrt(se2)/sdD)
    return pS.mean(),pW.mean()
for cfg in [(10,40,1,3),(25,25,3,1),(10,40,1.5,1),(10,40,1.2,1),(5,40,3,1),(3,40,3,1)]:
    print(cfg,"Student %.4f Welch %.4f"%rates(*cfg))
