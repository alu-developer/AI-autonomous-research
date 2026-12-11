import sys, numpy as np
sys.path.insert(0,'/tmp/rv_wc5e22/hlilv')
from study import sample, fit, auroc, MU
from scipy.stats import norm, t
def popauc(w): s=w[1:]; return norm.cdf(s@MU/np.sqrt(2)/np.linalg.norm(s))
rng=np.random.default_rng([999,7])  # own seeds, not main
def run(arms,R=2000):
    res={a:[] for a in arms}
    for r in range(R):
        for a,(p,n) in arms.items():
            w,_=fit(*sample(p,n,rng)); res[a].append(popauc(w))
    return {a:np.array(v) for a,v in res.items()}
arms={"BAL":(500,500),"IMB":(100,900),"IMB50":(50,950),"IMB20":(20,980),"BAL200":(100,100),"B1000pos":(1000,1000)}
r=run(arms)
for a in arms: print(a, "mean popAUC %.4f sd %.4f loss vs opt %.4f"%(r[a].mean(), r[a].std(), 0.70000-r[a].mean()))
d=r["BAL"]-r["IMB"]; print("pop-drop BAL-IMB mean %.4f sd %.4f"%(d.mean(), d.std()))
# test-set noise: empirical AUROC sd with 5000+5000
w,_=fit(*sample(500,500,rng)); Xt,yt=sample(5000,5000,rng)
a=[];
for i in range(300):
    Xt,yt=sample(5000,5000,rng); a.append(auroc(Xt@w[1:],yt))
print("test-set AUROC sd given w: %.4f"%np.std(a))
# power: with sd of drop and R=300, half-width
for sd in [d.std()]:
    q=t.ppf(1-0.0125,299); print("97.5%% CI half-width at R=300: %.5f"%(q*sd/np.sqrt(300)))
# prob supported if true drop = observed mean: P(lower > 0.01)
hw=q*d.std()/np.sqrt(300)
for true in [d.mean(),0.01,0.012,0.015]:
    se=d.std()/np.sqrt(300); print("true drop %.4f: P(sup)=%.3f P(notsup)=%.3f"%(true,1-norm.cdf((0.01-true)/se+q), norm.cdf((0.01-true)/se-q)))
