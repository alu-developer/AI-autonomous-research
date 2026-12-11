# Does the empirical-test-AUROC noise matter? paired difference empirical vs exact
import sys, numpy as np
sys.path.insert(0,'/tmp/rv_ywia6c/ktfue'); import study as S
from scipy.stats import norm
ex=lambda w: norm.cdf(w@S.MU/(np.sqrt(2)*np.linalg.norm(w)))
e=[]
for r in range(200):
    rng=np.random.default_rng([999,r,8]); Xt,yt=S.sample(5000,5000,rng)
    wb,_=S.fit(*S.sample(500,500,rng)); wi,_=S.fit(*S.sample(100,900,rng))
    de=S.auroc(Xt@wb[1:],yt)-S.auroc(Xt@wi[1:],yt); dx=ex(wb[1:])-ex(wi[1:]); e.append(de-dx)
print("emp-exact diff: mean %.5f sd %.5f"%(np.mean(e),np.std(e)))
