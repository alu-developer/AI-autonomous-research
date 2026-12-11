"""d3 checks: decompose frozen contrast into size vs ratio using packet functions; own seeds ending in 3."""
import sys, numpy as np
from scipy import stats
sys.path.insert(0,'/tmp/sc/adj_B/d3'); import study as s
ARMS={"BAL1000":(500,500),"IMB200":(20,180),"BAL200":(100,100),"IMB1000":(100,900),"BAL40":(20,20)}
R=300; res={a:[] for a in ARMS}; nc=0
for r in range(R):
    rng=np.random.default_rng([20261210,r,3]); Xt,yt=s.sample(5000,5000,rng)
    for a,(p,n) in ARMS.items():
        w,c=s.fit(*s.sample(p,n,rng)); nc+= (not c); res[a].append(s.auroc(Xt@w[1:],yt))
res={a:np.array(v) for a,v in res.items()}
q=stats.t.ppf(.9875,R-1)
for a in ARMS: print(a,"mean %.4f sd %.4f"%(res[a].mean(),res[a].std()))
for x,y in [("BAL1000","IMB200"),("BAL1000","BAL200"),("BAL200","IMB200"),("BAL1000","IMB1000"),("BAL40","IMB200")]:
    d=res[x]-res[y]; m=d.mean(); se=d.std(ddof=1)/np.sqrt(R); print(x,"-",y,"%.4f [%.4f, %.4f]"%(m,m-q*se,m+q*se))
print("nonconverged fits",nc)
mu=s.MU; print("oracle", stats.norm.cdf(np.linalg.norm(mu)/np.sqrt(2)))
