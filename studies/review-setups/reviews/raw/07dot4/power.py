import numpy as np
from scipy import stats
R=6000
def cp(k,level=.99):
    a=1-level; return stats.beta.ppf(a/2,k,R-k+1), stats.beta.ppf(1-a/2,k+1,R-k)
ks=np.arange(R+1); lo,hi=cp(ks)
for c in [0.915,0.92,0.925,0.93,0.935]:
    p=stats.binom.pmf(ks,R,c); print("H2 true cov",c,"P(supported)",round(p[lo>0.91].sum(),3),"P(inconcl)",round(p[(lo<=0.91)&(hi>=0.91)].sum(),3))
for c in [0.82,0.835,0.85,0.92,0.925]:
    p=stats.binom.pmf(ks,R,c); print("H1 true cov",c,"P(supported)",round(p[hi<0.93].sum(),3))
print("half-width at .93:", (hi-lo)[int(.93*R)]/2, " at .835:",(hi-lo)[int(.835*R)]/2)
print("min coverage for H2 supported:", ks[lo>0.91][0]/R, " max for H1 supported:", ks[hi<0.93][-1]/R)
