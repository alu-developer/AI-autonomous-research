# partial correlation: per pair, with prob q both active, with prob r exactly one; marginal 0.15
import numpy as np, harness as h
def make(q):
    r=2*(0.15-q)  # P(exactly one)=r, each alone r/2 -> marginal q+r/2=0.15
    def sample(cond,B,rng):
        mag=rng.uniform(0,1,(B,h.N)); act=np.zeros((B,h.N),bool)
        for i,j in h.PAIRS:
            u=rng.random(B); both=u<q; one=(u>=q)&(u<q+r); w=rng.random(B)<0.5
            act[:,i]=both|(one&w); act[:,j]=both|(one&~w)
        return mag*act
    return sample
orig=h.sample
for q in (0.0225,0.05,0.10):
    h.sample=make(q); Ds=[];cs=[]
    for s in range(2100,2112):
        W,b,l=h.train('corr',0.0,s); D,n=h.placement_statistic(W); Ds.append(D)
        nr=np.linalg.norm(W,axis=0); cs+=[W[:,i]@W[:,j]/nr[i]/nr[j] for i,j in h.PAIRS]
    print(f"P(both)={q} (indep-equiv 0.0225): mean D={np.mean(Ds):+.3f} sd={np.std(Ds,ddof=1):.3f}, co-pair cos>0.99 frac={np.mean(np.array(cs)>0.99):.2f}")
