import sys; sys.path.insert(0,'/tmp/rv_1zngp9/xtrgz')
import numpy as np, study as s
from scipy import stats
arms={"BAL1000":(500,500),"IMB200":(20,180),"BAL200":(100,100),"IMB1000":(100,900),"BAL40":(20,20)}
R=300; D={k:[] for k in arms}; nc={k:0 for k in arms}
for r in range(R):
    rng=np.random.default_rng([777,r,9]); Xt,yt=s.sample(5000,5000,rng)
    for k,(a,b) in arms.items():
        w,c=s.fit(*s.sample(a,b,rng)); D[k].append(s.auroc(Xt@w[1:],yt)); nc[k]+= (not c)
D={k:np.array(v) for k,v in D.items()}
for k in D: print(k,D[k].mean().round(4),D[k].std().round(4),"nonconv",nc[k])
def ci(d):
    m=d.mean();se=d.std(ddof=1)/len(d)**.5;q=stats.t.ppf(.9875,len(d)-1);return m.round(4),(m-q*se).round(4),(m+q*se).round(4),d.std(ddof=1).round(4)
for a,b in [("BAL1000","IMB200"),("BAL200","IMB200"),("BAL1000","IMB1000"),("BAL1000","BAL200")]:
    print(a,"-",b,ci(D[a]-D[b]))
from scipy.stats import norm
print("oracle",norm.cdf(np.linalg.norm(s.MU)/2**.5))
