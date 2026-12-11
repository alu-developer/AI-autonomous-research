import sys; sys.path.insert(0,'/tmp/rv_xb9ssr/ulbbl')
import numpy as np, harness as h, json
from scipy import stats
res=[]
for fam in "DL":
  for seed in range(1000,1006):
    m=h.MLPModel(fam,seed)
    X=np.random.default_rng(seed).standard_normal((1<<20,16))
    d=m.d(X)
    hist,pc=h.ground_truth_hist(m,n_log2=24,chunks=8,seed=seed)
    print(fam,seed,"d mean %.1f sd %.1f skew %.2f exkurt %.2f max %.1f q(1-1e-4) %.1f"%(d.mean(),d.std(),stats.skew(d),stats.kurtosis(d),d.max(),np.quantile(d,1-1e-4)),flush=True)
    for lp in (-5.5,-5,-4.5,-4.0):
      delta=h.delta_for_p(hist,pc,10**lp); p,se=h.p_from_hist(hist,pc,delta)
      r={"fam":fam,"seed":seed,"lp":lp,"delta":delta,"p":p,"rse":se/p}
      for name,fn in h.ESTIMATORS.items():
        errs=[abs(np.log10(max(fn(m,delta,1<<14,np.random.default_rng([seed,int(-lp*10),k])),1e-12)/p)) for k in range(10)]
        r[name]=float(np.median(errs))
      res.append(r); print({k:(round(v,3) if isinstance(v,float) else v) for k,v in r.items()},flush=True)
json.dump(res,open("pilot.json","w"))
