import numpy as np
from scipy import stats
rng=np.random.default_rng(777)  # independent scratch seed
for name,sd in {"C0":(1,1),"C1":(1,3)}.items():
    rs=[];rw=[]
    for _ in range(20):
        a=rng.normal(0,sd[0],(50000,10)); b=rng.normal(0,sd[1],(50000,40))
        rs.append((stats.ttest_ind(a,b,axis=1).pvalue<.05).mean()); rw.append((stats.ttest_ind(a,b,axis=1,equal_var=False).pvalue<.05).mean())
    print(name,"student %.4f welch %.4f (1e6 reps, se~0.0002)"%(np.mean(rs),np.mean(rw)))
