import numpy as np
from scipy import stats
N,MISS,B=200,0.3,2.0
def one(rng):
    x=rng.normal(size=N); y=1+B*x+rng.normal(size=N)
    keep=rng.uniform(size=N)>=MISS; x,y=x[keep],y[keep]; m=len(x)
    X=np.c_[np.ones(m),x]; b,*_=np.linalg.lstsq(X,y,rcond=None)
    rss=((y-X@b)**2).sum(); v=np.linalg.inv(X.T@X)[1,1]; q=stats.t.ppf(.975,m-2)
    seb=np.sqrt(rss/(N-2)*v); sef=np.sqrt(rss/(m-2)*v)
    return b[1]-B, abs(b[1]-B)<=q*seb, abs(b[1]-B)<=q*sef, m
R=20000
o=np.array([one(np.random.default_rng([20261203,r,2])) for r in range(R)],float)
print("R",R,"mean bias %.5f se %.5f"%(o[:,0].mean(),o[:,0].std(ddof=1)/np.sqrt(R)))
print("SD of slope error per dataset %.4f"%o[:,0].std(ddof=1))
print("coverage buggy (N-2) %.4f   fixed (m-2) %.4f"%(o[:,1].mean(),o[:,2].mean()))
print("mean m %.1f, sqrt((m-2)/198) %.3f"%(o[:,3].mean(),np.sqrt((o[:,3].mean()-2)/198)))
sd=o[:,0].std(ddof=1)
for R2 in [30,200,500]:
    hw=stats.t.ppf(.9875,R2-1)*sd/np.sqrt(R2); print("H1 R=%d expected half-width %.4f"%(R2,hw))
# P(H1 supported) at R=30 by simulation of means
rng=np.random.default_rng(1)
for R2 in [30,100,200,400]:
    s=0
    for _ in range(2000):
        b=o[rng.integers(0,R,R2),0]; m=b.mean(); h=stats.t.ppf(.9875,R2-1)*b.std(ddof=1)/np.sqrt(R2)
        s+= (m-h>=-.02 and m+h<=.02)
    print("P(H1 supported) R=%d: %.3f"%(R2,s/2000))
def cp(k,n,l=.99):
    a=1-l; return (stats.beta.ppf(a/2,k,n-k+1) if k>0 else 0, stats.beta.ppf(1-a/2,k+1,n-k) if k<n else 1)
print("CP R=30 k=30:",cp(30,30)," k=29:",cp(29,30)," k=27:",cp(27,30))
for R2 in [30,200,1000,1500,2000,3000]:
    p=sum(stats.binom.pmf(k,R2,.95) for k in range(R2+1) if cp(k,R2)[0]>=.93 and cp(k,R2)[1]<=.97)
    pn=sum(stats.binom.pmf(k,R2,.90) for k in range(R2+1) if cp(k,R2)[1]<.93)
    print("R=%d P(H2 supported | true cov .95)=%.3f  P(H2 'not supported'| true .90)=%.3f"%(R2,p,pn))
print("P(m<3)=",stats.binom.cdf(2,200,.7))
