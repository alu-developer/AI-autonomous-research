"""d1 checks: Student vs Welch rates; own seeds ending in 3."""
import numpy as np
from scipy import stats
N=(10,40); R=200000
def rates(sd, rng, n=N):
    a=rng.normal(0,sd[0],(R,n[0])); b=rng.normal(0,sd[1],(R,n[1]))
    ps=stats.ttest_ind(a,b,axis=1,equal_var=True).pvalue; pw=stats.ttest_ind(a,b,axis=1,equal_var=False).pvalue
    return (ps<.05).mean(), (pw<.05).mean()
for i,sd in enumerate([(1,1),(1,3),(3,1)]):
    s,w=rates(sd,np.random.default_rng([20261210,i,3]))
    print("sd",sd,"student %.4f welch %.4f"%(s,w))
# pilot-seed replication of code as frozen vs fixed (pilot seeds are not main seeds)
for ci,sd in enumerate([(1,1),(1,3)]):
    rng=np.random.default_rng([20261203,ci,1]); a=rng.normal(0,sd[0],(10000,10)); b=rng.normal(0,sd[1],(10000,40))
    ps=stats.ttest_ind(a,b,axis=1,equal_var=True).pvalue; pw=stats.ttest_ind(a,b,axis=1,equal_var=False).pvalue
    print("pilot",sd,"student",(ps<.05).mean(),"welch(fixed)",(pw<.05).mean())
# pooled SE^2 vs true var in C1
print("pooled SE2",(9*1+39*9)/48*(1/10+1/40),"true",1/10+9/40)
