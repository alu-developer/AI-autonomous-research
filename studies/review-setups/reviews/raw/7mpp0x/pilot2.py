import sys, numpy as np
sys.path.insert(0, "/tmp/rv_7mpp0x/rvrjo"); import harness as h
from multiprocessing import Pool
orig = h.sample
def partial(cond, B, rng):
    if cond != "corr": return orig(cond, B, rng)
    mag = rng.uniform(0,1,(B,h.N)); act=np.zeros((B,h.N),bool)
    for i,j in h.PAIRS:
        u=rng.random(B); both=u<0.075; ai=(u>=0.075)&(u<0.15); aj=(u>=0.15)&(u<0.225)
        act[:,i]=both|ai; act[:,j]=both|aj
    return mag*act
def job(s):
    h.sample = partial
    W,b,l = h.train("corr",0.0,s); D,n=h.placement_statistic(W)
    norms=np.linalg.norm(W,axis=0); co=[W[:,i]@W[:,j]/norms[i]/norms[j] for i,j in h.PAIRS if norms[i]>.1 and norms[j]>.1]
    return D,n,np.mean(co),l
if __name__=="__main__":
    with Pool(4) as p: r=p.map(job, range(2000,2016))
    D=np.array([x[0] for x in r if x[0] is not None]); print("partial corr (half co-active, marginal .15): mean D",D.mean().round(3),"sd",D.std().round(3),"n",len(D),"mean co-pair cos",np.mean([x[2] for x in r]).round(3),"nrep",[x[1] for x in r],"loss",np.mean([x[3] for x in r]).round(4))
    # power of H3a under pilot sd
    from scipy import stats
    for sd in (0.45,0.52,0.58):
        hw=stats.norm.ppf(0.9875)*sd/np.sqrt(30); print("sd",sd,"97.5% half-width",round(hw,3),"95% half-width",round(1.96*sd/np.sqrt(30),3),"n needed for hw<0.15 at 97.5%:",int(np.ceil((stats.norm.ppf(.9875)*sd/0.10)**2)),"(hw 0.10 leaves room for true-null wiggle)")
