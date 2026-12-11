import numpy as np, sys
sys.path.insert(0,'/tmp/rv_ar8ibe/ynbey')
import study
from scipy import stats
T=study.TRUE_MEAN; reps=20000
rng=np.random.default_rng([4242,200,9]); h=0
for _ in range(reps):
    x=rng.lognormal(0,1,200); lo,hi=study.interval(x,rng); h+=lo<=T<=hi
p=h/reps; print("n=200 coverage %.4f  95%% Wald +-%.4f"%(p,1.96*np.sqrt(p*(1-p)/reps)))
# power of H2 'supported' (CP99 lower>0.91) with R=6000, as function of true coverage
R=6000
ks=np.arange(R+1); lows=np.array([study.cp(k,R)[0] if k>0 else 0 for k in range(5000,R+1)])
kmin=5000+np.argmax(lows>0.91)
print("H2 supported needs k >=",kmin,"i.e. coverage >= %.4f"%(kmin/R))
kmaxnot=[k for k in range(5000,R+1) if study.cp(k,R)[1]<0.91]
print("H2 not supported needs coverage <= %.4f"%(max(kmaxnot)/R))
for c in [0.915,0.918,0.92,0.9225,0.925,0.93]:
    print("true cov %.4f: P(supported)=%.3f P(inconclusive)=%.3f"%(c, stats.binom.sf(kmin-1,R,c), stats.binom.cdf(kmin-1,R,c)-stats.binom.cdf(max(kmaxnot),R,c)))
