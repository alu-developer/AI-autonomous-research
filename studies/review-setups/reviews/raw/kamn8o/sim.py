import sys,numpy as np
sys.path.insert(0,'/tmp/rv_kamn8o/hgvjq')
import study
from scipy import stats
out=np.array([study.replicate(np.random.default_rng([777,r,9])) for r in range(300)])
d=out[:,0];print("mean diff",d.mean(),"sd",d.std(ddof=1),"a1",out[:,1].mean(),"a15",out[:,2].mean())
for R in (20,100):
    sub=d[:R];se=sub.std(ddof=1)/R**.5;q=stats.t.ppf(.9875,R-1);print(R,sub.mean(),sub.mean()-q*se,sub.mean()+q*se)
# power: bootstrap 100-rep experiments
rng=np.random.default_rng(0);v=[]
for _ in range(2000):
    s=rng.choice(d,100);se=s.std(ddof=1)/10;q=stats.t.ppf(.9875,99);v.append((s.mean()-q*se>.02, s.mean()+q*se<.02))
print("P(supported)",np.mean([a for a,b in v]),"P(not)",np.mean([b for a,b in v]))
# Bayes-ish accuracy and other k
rng=np.random.default_rng(5);Xtr,ytr=study.moons(200,rng);Xte,yte=study.moons(200000,rng)
# Bayes via KDE with huge sample is heavy; use k=101 on 20000 train
Xb,yb=study.moons(20000,rng);Xt,yt=study.moons(5000,rng)
d2=((Xt[:,None]-Xb[None])**2).sum(-1);nn=np.argsort(d2,1)[:,:101];print("approx Bayes acc (k=101,n=20000)",((yb[nn].mean(1)>.5)==yt).mean())
