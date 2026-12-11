import sys, numpy as np
sys.path.insert(0, "/tmp/rv_z9ih4e/aimya")
import study
from scipy import stats
# 1) seeding bug: does each replicate in the pilot loop give the same result?
outs=[study.replicate(np.random.default_rng([20261203,1])) for r in range(3)]
print("pilot loop as coded (3 reps):", outs)
# 2) correct pilot seeds [20261203, rep, 1]
def run(noise, R, tag=1, ntr=200):
    study.NOISE=noise
    o=np.array([study.replicate(np.random.default_rng([20261203,r,tag])) for r in range(R)])
    d=o[:,0]; m=d.mean(); se=d.std(ddof=1)/np.sqrt(R); q=stats.t.ppf(1-0.0125,R-1)
    return m, m-q*se, m+q*se, o[:,1].mean(), o[:,2].mean(), d.std(ddof=1)
for nz in [0.05,0.1,0.2,0.3,0.4]:
    print("noise",nz, ["%.4f"%x for x in run(nz,20)])
# Bayes accuracy approx at noise 0.05 & overlap check: min distance between moons' curves
t=np.linspace(0,np.pi,4000); A=np.c_[np.cos(t),np.sin(t)]; B=np.c_[1-np.cos(t),0.5-np.sin(t)]
dmin=np.sqrt(((A[:,None]-B[None])**2).sum(-1)).min(); print("min curve gap", dmin, "gap/sd(0.05)", dmin/0.05, " half-gap in sd units", dmin/2/0.05)
