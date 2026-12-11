import sys, numpy as np
sys.path.insert(0, "/tmp/rv_lh2yje/iecsh")
import study
from scipy import stats
def run(arms, R=300, seed=7):
    res={k:[] for k in arms}; conv={k:0 for k in arms}
    for r in range(R):
        rng=np.random.default_rng([999,r,seed])
        Xt,yt=study.sample(5000,5000,rng)
        for k,(p,n) in arms.items():
            w,c=study.fit(*study.sample(p,n,rng)); res[k].append(study.auroc(Xt@w[1:],yt)); conv[k]+= (not c)
    return {k:np.array(v) for k,v in res.items()}, conv
arms={"BAL1000":(500,500),"IMB200":(20,180),"BAL200":(100,100),"IMB1000":(100,900),"BAL40pos":(20,20)}
res,conv=run(arms)
for k,v in res.items(): print(k, "mean %.4f sd %.4f min %.4f"%(v.mean(),v.std(),v.min()), "nonconv",conv[k])
def ci(d):
    m=d.mean(); se=d.std(ddof=1)/np.sqrt(len(d)); q=stats.t.ppf(1-0.0125,len(d)-1); return m,m-q*se,m+q*se
for a,b in [("BAL1000","IMB200"),("BAL1000","BAL200"),("BAL200","IMB200"),("BAL1000","IMB1000"),("BAL40pos","IMB200")]:
    print(a,"-",b,"drop mean, CI: %.4f [%.4f, %.4f]"%ci(res[a]-res[b]))
from scipy.stats import norm
print("oracle", norm.cdf(np.linalg.norm(study.MU)/np.sqrt(2)))
