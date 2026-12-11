import sys, numpy as np
sys.path.insert(0,'/tmp/rv_v7olvk/hqddv')
import study
from scipy import stats
# 1 bug-as-coded coverage on many own seeds
rng=np.random.default_rng(777)
o=np.array([study.one(rng) for _ in range(20000)])
print("coded: mean bias",o[:,0].mean(),"sd",o[:,0].std(),"coverage",o[:,1].mean())
# corrected
def fixed(rng):
    N=200;x=rng.normal(size=N);y=1+2*x+rng.normal(size=N);k=rng.uniform(size=N)>=.3;x,y=x[k],y[k];m=len(x)
    X=np.c_[np.ones(m),x];b=np.linalg.lstsq(X,y,rcond=None)[0];s2=((y-X@b)**2).sum()/(m-2)
    se=np.sqrt(s2*np.linalg.inv(X.T@X)[1,1]);q=stats.t.ppf(.975,m-2);return b[1]-2,int(abs(b[1]-2)<=q*se)
f=np.array([fixed(rng) for _ in range(20000)]);print("fixed: bias",f[:,0].mean(),"sd",f[:,0].std(),"cov",f[:,1].mean())
# power of verdict rules, 30 reps, using fixed and coded
def verdicts(gen,R=30,T=3000):
    from collections import Counter
    c1=Counter();c2=Counter()
    for _ in range(T):
        out=np.array([gen(rng) for _ in range(R)]);b=out[:,0];m=b.mean();se=b.std(ddof=1)/np.sqrt(R);q=stats.t.ppf(.9875,R-1)
        lo,hi=m-q*se,m+q*se
        c1["sup" if lo>=-.02 and hi<=.02 else ("not" if hi<-.02 or lo>.02 else "inc")]+=1
        k=int(out[:,1].sum());a=.01
        cl=stats.beta.ppf(a/2,k,R-k+1) if k>0 else 0;ch=stats.beta.ppf(1-a/2,k+1,R-k) if k<R else 1
        c2["sup" if cl>=.93 and ch<=.97 else ("not" if ch<.93 or cl>.97 else "inc")]+=1
    return c1,c2
print("fixed",verdicts(fixed,T=1000));print("coded",verdicts(study.one,T=1000))
# CP at best case k=29,30
for k in (27,28,29,30):print(k,stats.beta.ppf(.005,k,30-k+1),)
print("reps needed for H1 half-width .02:", (stats.t.ppf(.9875,200)*f[:,0].std()/.02)**2)
