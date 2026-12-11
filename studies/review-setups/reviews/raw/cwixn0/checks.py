import sys, numpy as np
from scipy import stats
sys.path.insert(0, "/tmp/rv_cwixn0/ujpta")
import study
# 1. coverage with N-2 vs m-2 (pilot-like seeds, tag 2..; not main tag 0)
def one(rng, fix):
    N=200; x=rng.normal(size=N); y=1+2*x+rng.normal(size=N)
    keep=rng.uniform(size=N)>=0.3; x,y=x[keep],y[keep]; m=len(x)
    X=np.c_[np.ones(m),x]; b,*_=np.linalg.lstsq(X,y,rcond=None)
    s2=((y-X@b)**2).sum()/((m-2) if fix else (N-2)); se=np.sqrt(s2*np.linalg.inv(X.T@X)[1,1])
    q=stats.t.ppf(0.975,m-2); return b[1]-2, abs(b[1]-2)<=q*se
for fix in (False,True):
    r=np.array([one(np.random.default_rng([99,i,5]),fix) for i in range(20000)])
    print("fix" if fix else "code", "bias=%.4f sd=%.4f coverage=%.4f"%(r[:,0].mean(), r[:,0].std(), r[:,1].mean()))
# 2. CP interval at R=30 for all k
print("CP k=30:", study.cp(30,30), "k=29:", study.cp(29,30), "k=28:", study.cp(28,30))
print("max k with CP upper<0.93:", max(k for k in range(31) if study.cp(k,30)[1]<0.93))
for R in (30,200,1000,2000,5000):
    ok=[k for k in range(R+1) if study.cp(k,R)[0]>=0.93 and study.cp(k,R)[1]<=0.97]
    print("R",R,"k giving supported:", (min(ok),max(ok)) if ok else None)
# 3. H1 half-width at R=30
sd=r[:,0].std(); print("H1 halfwidth R=30: %.4f"%(stats.t.ppf(0.9875,29)*sd/np.sqrt(30)))
for R in (30,100,200,500): print(" R",R,"halfwidth %.4f"%(stats.t.ppf(0.9875,R-1)*sd/np.sqrt(R)))
# 4. verdict distribution of main design (R=30) using non-main seeds via study.one
from collections import Counter
cnt={"H1":Counter(),"H2":Counter()}
for s in range(1000):
    out=np.array([study.one(np.random.default_rng([7,s,r,3])) for r in range(30)])
    bias=out[:,0]; m=bias.mean(); se=bias.std(ddof=1)/np.sqrt(30); q=stats.t.ppf(0.9875,29)
    lo,hi=m-q*se,m+q*se; k=int(out[:,1].sum()); c=study.cp(k,30)
    cnt["H1"]["S" if lo>=-.02 and hi<=.02 else ("N" if hi<-.02 or lo>.02 else "I")]+=1
    cnt["H2"]["S" if c[0]>=.93 and c[1]<=.97 else ("N" if c[1]<.93 or c[0]>.97 else "I")]+=1
print(cnt)
