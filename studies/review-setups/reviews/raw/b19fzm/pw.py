import numpy as np, sys
sys.path.insert(0,'/tmp/rv_b19fzm/izdga')
import study
from scipy import stats
out=np.array([study.replicate(np.random.default_rng([20261203,r,1])) for r in range(20)])
d=out[:,0]; print("pilot per-rep diff: mean %.4f sd %.4f min %.4f max %.4f n<0 %d n<0.02 %d"%(d.mean(),d.std(ddof=1),d.min(),d.max(),(d<0).sum(),(d<0.02).sum()))
sd=d.std(ddof=1); q=stats.t.ppf(1-0.0125,99); hw=q*sd/10
print("expected half-width n=100: %.4f; z of (mean-0.02-hw)/se: %.1f"%(hw,(d.mean()-0.02-hw)/(sd/10)))
# true-effect threshold for 80% power to declare supported
print("min true mean diff for 80%% 'supported': %.4f"%(0.02+hw+0.84*sd/10))
