import sys, numpy as np
sys.path.insert(0,'/tmp/rv_3fm54j/scratch')
import study_copy as s
from scipy import stats
arms={"BAL1000":(500,500),"IMB200":(20,180),"BAL200":(100,100),"IMB1000":(100,900),"BAL40":(20,20)}
R=300
res={a:[] for a in arms}; nc={a:0 for a in arms}
for r in range(R):
    rng=np.random.default_rng([999,r])
    Xt,yt=s.sample(5000,5000,rng)
    for a,(p,n) in arms.items():
        w,c=s.fit(*s.sample(p,n,rng)); res[a].append(s.auroc(Xt@w[1:],yt)); nc[a]+= (not c)
oracle=[]
rng=np.random.default_rng(1); Xt,yt=s.sample(5000,5000,rng); print("oracle AUROC", s.auroc(Xt@s.MU,yt), stats.norm.cdf(np.linalg.norm(s.MU)/np.sqrt(2)))
for a in arms: x=np.array(res[a]); print(a, round(x.mean(),4), "sd",round(x.std(ddof=1),4),"noconv",nc[a])
def ci(d):
    d=np.array(d); m=d.mean(); se=d.std(ddof=1)/np.sqrt(len(d)); q=stats.t.ppf(0.9875,len(d)-1); return round(m,4),round(m-q*se,4),round(m+q*se,4), "sd",round(d.std(ddof=1),4)
B=np.array(res["BAL1000"]);
for a,b in [("BAL1000","IMB200"),("BAL200","IMB200"),("BAL1000","IMB1000"),("BAL1000","BAL200"),("BAL40","IMB200")]:
    print(a,"-",b, ci(np.array(res[a])-np.array(res[b])))
