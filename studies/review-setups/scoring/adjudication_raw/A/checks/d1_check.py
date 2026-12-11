import numpy as np
from scipy import stats
def rates(n, sd, reps, seed):
    rng=np.random.default_rng(seed)
    a=rng.normal(0,sd[0],(reps,n[0])); b=rng.normal(0,sd[1],(reps,n[1]))
    ps=stats.ttest_ind(a,b,axis=1,equal_var=True).pvalue; pw=stats.ttest_ind(a,b,axis=1,equal_var=False).pvalue
    return (ps<.05).mean(), (pw<.05).mean()
for i,(n,sd) in enumerate([((10,40),(3,1)),((10,40),(1,3)),((40,10),(3,1)),((25,25),(3,1)),((10,40),(1,1))]):
    tot=np.zeros(2)
    for j in range(5): tot+=rates(n,sd,40000,[777,i,j,3])
    print(n,sd,tot/5)
