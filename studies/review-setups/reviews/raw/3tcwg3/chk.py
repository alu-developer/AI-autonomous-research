import numpy as np
from scipy import stats
rng=np.random.default_rng(777)
def run(n,sd,reps=200000):
    a=rng.normal(0,sd[0],(reps,n[0]));b=rng.normal(0,sd[1],(reps,n[1]))
    return (stats.ttest_ind(a,b,axis=1).pvalue<.05).mean(),(stats.ttest_ind(a,b,axis=1,equal_var=False).pvalue<.05).mean()
for n,sd in [((10,40),(1,1)),((10,40),(3,1)),((10,40),(1,3)),((40,10),(3,1)),((10,40),(1,2))]:
    print(n,sd,run(n,sd))
print("hw99 at .05, 20000:",2.576*(.05*.95/20000)**.5)
