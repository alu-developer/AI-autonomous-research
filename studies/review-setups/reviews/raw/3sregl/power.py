import numpy as np
from scipy import stats
R=6000
def cp(k,level=.99):
    a=1-level
    lo=stats.beta.ppf(a/2,k,R-k+1) if k>0 else 0; hi=stats.beta.ppf(1-a/2,k+1,R-k) if k<R else 1
    return lo,hi
ks=np.arange(R+1); los=np.array([cp(k)[0] for k in ks]); his=np.array([cp(k)[1] for k in ks])
for p in [0.84,0.90,0.91,0.915,0.92,0.926,0.93,0.94]:
    pm=stats.binom.pmf(ks,R,p)
    print(f"true={p}: H2 P(sup: lo>0.91)={pm[los>0.91].sum():.3f} P(notsup: hi<0.91)={pm[his<0.91].sum():.3f} | H1 P(sup: hi<0.93)={pm[his<0.93].sum():.3f} | alt H2 bar 0.93: P(lo>0.93)={pm[los>0.93].sum():.3f} P(incon)={pm[(los<=0.93)&(his>=0.93)].sum():.3f}")
k=int(.926*R); print("CP99 at cov .926:",cp(k), "half-width", (cp(k)[1]-cp(k)[0])/2)
