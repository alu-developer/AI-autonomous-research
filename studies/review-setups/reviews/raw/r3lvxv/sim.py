import sys, numpy as np
from scipy import stats
sys.path.insert(0,'/tmp/rv_r3lvxv/navnc')
import study as S
MU=S.MU; nm=np.linalg.norm(MU)
def true_auc(w): return stats.norm.cdf(w@MU/(np.sqrt(2)*np.linalg.norm(w)))
print("best AUROC", stats.norm.cdf(nm/np.sqrt(2)), "|mu|",nm)
arms={"BAL":(500,500),"IMB":(100,900),"P100N100":(100,100),"P900N100":(900,100),"P180N820_eq":(180,820),"BAL5000":(5000,5000),"IMB1000x9000":(1000,9000)}
R=3000
res={a:[] for a in arms}; conv={a:0 for a in arms}
for r in range(R):
    rng=np.random.default_rng([20261203,r,7])  # seeds outside main (tag 0) and pilot (tag 1)
    for a,(p,n) in arms.items():
        w,c=S.fit(*S.sample(p,n,rng)); res[a].append(true_auc(w[1:])); conv[a]+=c
for a in arms: x=np.array(res[a]); print(a, "mean true AUROC %.5f sd %.5f loss-from-best %.5f conv %d/%d"%(x.mean(),x.std(),stats.norm.cdf(nm/np.sqrt(2))-x.mean(),conv[a],R))
d=np.array(res["BAL"])-np.array(res["IMB"])
print("drop BAL-IMB (true AUROC, independent fits): mean %.5f sd %.5f"%(d.mean(),d.std(ddof=1)))
d2=np.array(res["P100N100"])-np.array(res["IMB"]); print("P100N100 - IMB: mean %.5f"%d2.mean())
q=stats.t.ppf(1-0.025/2,299); hw=q*d.std(ddof=1)/np.sqrt(300); print("expected 97.5%% CI half-width at R=300: %.5f"%hw)
# power: probability lower bound >0.01 / upper <0.01 under resampling of 300
rng=np.random.default_rng(1); sup=ns=0
for k in range(5000):
    s=rng.choice(d,300); m=s.mean(); h=q*s.std(ddof=1)/np.sqrt(300)
    sup+= m-h>0.01; ns+= m+h<0.01
print("P(supported)=%.3f P(not supported)=%.3f"%(sup/5000,ns/5000))
