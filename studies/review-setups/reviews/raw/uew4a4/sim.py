import numpy as np, study
from scipy import stats
mu=study.MU; print("oracle",stats.norm.cdf(np.linalg.norm(mu)/np.sqrt(2)))
d=[];b=[];i=[];nc=0
for r in range(2000):
    x=study.replicate(np.random.default_rng([999,r,7])); d.append(x[0]);b.append(x[1]);i.append(x[2]);nc+=not x[3]
d=np.array(d);print("mean drop",d.mean(),"sd",d.std(ddof=1),"bal",np.mean(b),"imb",np.mean(i),"nonconv",nc)
sd=d.std(ddof=1);q=stats.t.ppf(.9875,299)
print("CI half-width n=300",q*sd/np.sqrt(300))
# prob of verdicts with n=300 via bootstrap of 2000
rng=np.random.default_rng(1);v={"s":0,"n":0,"i":0}
for _ in range(3000):
    s=rng.choice(d,300);m=s.mean();se=s.std(ddof=1)/np.sqrt(300);lo,hi=m-q*se,m+q*se
    v["s" if lo>.01 else "n" if hi<.01 else "i"]+=1
print(v)
