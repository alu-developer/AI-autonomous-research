import numpy as np
# const baseline: depends only on the target draw design, not on the model
rng=np.random.default_rng(1); lo,hi=np.log10(3e-6),-3
res=[]
for rep in range(2000):
    lp=rng.uniform(lo,hi,(24,6))
    errs=[]
    for s in range(24):
        c=np.delete(lp,s,0).mean()
        e=np.abs(c-lp[s]); errs+=list(e[lp[s]<-4])
    res.append(np.mean(errs))
print("const mean abs log10 err over rare targets: mean %.3f, 2.5-97.5%% [%.3f, %.3f]"%(np.mean(res),*np.quantile(res,[.025,.975])))
print("=> H2 'GLD clearly better' needs mean gld error < about %.2f"%(np.mean(res)-0.25))
