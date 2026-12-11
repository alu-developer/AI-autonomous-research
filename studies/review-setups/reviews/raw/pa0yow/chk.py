import numpy as np
from scipy import stats
rng=np.random.default_rng(777)
R=200000
for sd in [(1,1),(1,3),(3,1)]:
    a=rng.normal(0,sd[0],(R,10)); b=rng.normal(0,sd[1],(R,40))
    for ev in (True,False):
        p=stats.ttest_ind(a,b,axis=1,equal_var=ev).pvalue
        print(sd,"Student" if ev else "Welch",(p<.05).mean())
