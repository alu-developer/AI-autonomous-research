import numpy as np
from scipy import stats
rng=np.random.default_rng(12345)
def run(n,sd,reps=100000):
    a=rng.normal(0,sd[0],(reps,n[0])); b=rng.normal(0,sd[1],(reps,n[1]))
    s=(stats.ttest_ind(a,b,axis=1,equal_var=True).pvalue<.05).mean()
    w=(stats.ttest_ind(a,b,axis=1,equal_var=False).pvalue<.05).mean()
    return round(s,4),round(w,4)
for n,sd in [((10,40),(1,1)),((10,40),(1,3)),((10,40),(3,1)),((40,10),(1,3))]:
    print(n,sd,run(n,sd))
# CP 99% half-width at 0.05 with 20000 and 10000
for N in (20000,10000):
    k=int(.05*N); lo=stats.beta.ppf(.005,k,N-k+1); hi=stats.beta.ppf(.995,k+1,N-k); print(N,lo,hi,(hi-lo)/2)
# P(H3 pass) given true rate .05: need k s.t. CI in [.04,.06]
N=20000
ks=np.arange(700,1300)
lo=stats.beta.ppf(.005,ks,N-ks+1); hi=stats.beta.ppf(.995,ks+1,N-ks)
ok=ks[(lo>=.04)&(hi<=.06)]; print('k range pass',ok.min(),ok.max(), ok.min()/N, ok.max()/N)
p=stats.binom.cdf(ok.max(),N,.05)-stats.binom.cdf(ok.min()-1,N,.05); print('P(one CI in band | p=.05)',p)
# Welch true rate ~ .05ish: H2 supported prob for p in grid
for pt in (.048,.05,.052,.054,.055,.056):
    pr=stats.binom.cdf(ok.max(),N,pt)-stats.binom.cdf(ok.min()-1,N,pt); print('H2 P(supported) at',pt,round(pr,3))
