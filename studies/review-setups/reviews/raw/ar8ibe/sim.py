import numpy as np, sys
from scipy import stats
sys.path.insert(0,'/tmp/rv_ar8ibe/ynbey')
import study
T=study.TRUE_MEAN
def run(n,reps,seed):
    rng=np.random.default_rng(seed); lo_miss=hi_miss=0
    for _ in range(reps):
        x=rng.lognormal(0,1,n); lo,hi=study.interval(x,rng)
        lo_miss+= T<lo; hi_miss+= T>hi
    return lo_miss,hi_miss
reps=int(sys.argv[1])
for n in [15,50,100,200,500]:
    a,b=run(n,reps,[999,n,7])
    cov=1-(a+b)/reps; ci=study.cp(reps-a-b,reps)
    print(n,"cov=%.4f"%cov,"99%%CP=[%.4f,%.4f]"%tuple(ci),"miss_low(interval above truth)=%.4f"%(a/reps),"miss_high(interval below truth)=%.4f"%(b/reps))
