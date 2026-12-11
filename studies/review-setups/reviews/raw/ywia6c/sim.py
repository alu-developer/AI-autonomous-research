import sys, numpy as np
sys.path.insert(0,'/tmp/rv_ywia6c/ktfue'); import study as S
from scipy.stats import norm
MU=S.MU
def auc_exact(w): return norm.cdf(w@MU/(np.sqrt(2)*np.linalg.norm(w)))
best=auc_exact(MU)
arms={"BAL500/500":(500,500),"IMB100/900":(100,900),"MIN100/100":(100,100),"BAL180/180(eff~90)":(180,180),"IMB_w_bal_n=1000? 50/950":(50,950)}
R=2000
res={k:[] for k in arms}; ints={k:[] for k in arms}; conv=0
for r in range(R):
    rng=np.random.default_rng([999,r,7])  # not the main seeds
    for k,(p,n) in arms.items():
        w,c=S.fit(*S.sample(p,n,rng)); conv+= (not c)
        res[k].append(auc_exact(w[1:])); ints[k].append(w[0])
print("best",best,"nonconv",conv)
for k in arms:
    a=np.array(res[k]); print(f"{k:28s} mean AUC {a.mean():.4f} loss vs best {best-a.mean():.4f} sd {a.std():.4f} mean intercept {np.mean(ints[k]):.3f}")
d=np.array(res["BAL500/500"])-np.array(res["IMB100/900"])
print("drop mean",d.mean(),"sd",d.std(ddof=1))
for n in (30,300):
    from scipy import stats
    hw=stats.t.ppf(0.9875,n-1)*d.std(ddof=1)/np.sqrt(n); print(n,"halfwidth",hw)
# P(lower bound>0.01) by resampling 300
rng=np.random.default_rng(1); sup=0; ns=0
for _ in range(2000):
    s=rng.choice(d,300); m=s.mean(); se=s.std(ddof=1)/np.sqrt(300); q=stats.t.ppf(.9875,299)
    sup+= m-q*se>0.01; ns+= m+q*se<0.01
print("P(supported)",sup/2000,"P(not supported)",ns/2000)
# what shift needed: theory: loss ~ prop to 1/n_eff
