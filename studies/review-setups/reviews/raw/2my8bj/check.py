import numpy as np, sys
from scipy import stats
sys.path.insert(0,'/tmp/rv_2my8bj/dzjtz'); import study
# 1) coverage with code as written vs corrected df, large pilot-only seeds (tag 2)
def one_fixed(rng):
    N,MISS,BETA=200,0.3,2.0
    x=rng.normal(size=N); y=1+BETA*x+rng.normal(size=N)
    keep=rng.uniform(size=N)>=MISS; x,y=x[keep],y[keep]; m=len(x)
    X=np.c_[np.ones(m),x]; b,*_=np.linalg.lstsq(X,y,rcond=None)
    s2=((y-X@b)**2).sum()/(m-2); se=np.sqrt(s2*np.linalg.inv(X.T@X)[1,1])
    q=stats.t.ppf(0.975,m-2); return b[1]-BETA,int(b[1]-q*se<=BETA<=b[1]+q*se)
R=20000
a=np.array([study.one(np.random.default_rng([99,r,2])) for r in range(R)])
f=np.array([one_fixed(np.random.default_rng([99,r,2])) for r in range(R)])
print("coverage as coded:",a[:,1].mean()," corrected:",f[:,1].mean())
print("bias mean",a[:,0].mean(),"sd of slope",a[:,0].std())
sd=a[:,0].std()
# analytic coverage as coded
m=140; print("analytic coded cov approx", 2*stats.t.cdf(stats.t.ppf(.975,m-2)*np.sqrt((m-2)/198),m-2)-1)
# 2) H1 power by R
for Rr in [30,60,100,150,200,300]:
    hw=stats.t.ppf(.9875,Rr-1)*sd/np.sqrt(Rr)
    # P(supported) with true bias 0 : interval inside +-0.02 => |mean| <= 0.02-hw
    p = 0 if hw>=0.02 else 2*stats.norm.cdf((0.02-hw)/(sd/np.sqrt(Rr)))-1
    print("R",Rr,"H1 halfwidth",round(hw,4),"P(supported|bias=0)",round(p,3))
# 3) H2: best possible CP interval for R=30 and required R
for Rr in [30,200,500,1000,1500,2000,3000]:
    # prob supported when true cov=0.95
    ks=np.arange(Rr+1); pm=stats.binom.pmf(ks,Rr,0.95)
    ok=[study.cp(k,Rr)[0]>=0.93 and study.cp(k,Rr)[1]<=0.97 for k in ks]
    print("R",Rr,"P(H2 supported|cov=.95)",round(pm[ok].sum(),3),"CP at k=round(.95R)",[round(v,3) for v in study.cp(int(round(.95*Rr)),Rr)])
