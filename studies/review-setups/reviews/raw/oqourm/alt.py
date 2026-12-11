import numpy as np
from scipy import stats
N,B=200,2.0
def run(mech,R=4000,seed=7,zq=False):
    rng=np.random.default_rng(seed); bs=[];cv=[]
    for r in range(R):
        x=rng.normal(size=N); y=1+B*x+rng.normal(size=N)
        if mech=="mcar": p=np.full(N,0.3)
        elif mech=="mar_x": p=1/(1+np.exp(-(-1.0+1.5*x)))   # missingness of x depends on x
        elif mech=="mnar_y": p=1/(1+np.exp(-(-1.0+0.8*y)))  # depends on y
        keep=rng.uniform(size=N)>=p; xx,yy=x[keep],y[keep]; m=len(xx)
        X=np.c_[np.ones(m),xx]; b,*_=np.linalg.lstsq(X,yy,rcond=None)
        s2=((yy-X@b)**2).sum()/(m-2); se=np.sqrt(s2*np.linalg.inv(X.T@X)[1,1])
        q=stats.norm.ppf(.975) if zq else stats.t.ppf(.975,m-2)
        bs.append(b[1]-B); cv.append(abs(b[1]-B)<=q*se)
    bs=np.array(bs); return mech, zq, round(bs.mean(),4), round(bs.std(ddof=1)/np.sqrt(R),5), round(np.mean(cv),4), round(1-keep.mean(),2)
for m in ["mcar","mar_x","mnar_y"]: print(run(m))
print(run("mcar",zq=True))
