import sys, numpy as np
sys.path.insert(0,'/tmp/rv_2k9gyc/xaocr')
import study as S
R=300
def run(p,tau,tag):
    out=[]
    for r in range(R):
        rng=np.random.default_rng([999,p,r,tag,int(tau*1000)])
        beta=rng.normal(0,tau,p); X=rng.normal(size=(60,p)); y=X@beta+rng.normal(0,1,60)
        Xt=rng.normal(size=(2000,p)); yt=Xt@beta+rng.normal(0,1,2000)
        lam=S.cv_lambda(X,y,rng); mse=lambda b: float(((Xt@b-yt)**2).mean())
        o=mse(S.ols(X,y)); rg=mse(S.ridge(X,y,lam)); nul=mse(np.zeros(p)); orc=mse(S.ridge(X,y,1/tau**2))
        out.append((o-rg,o-nul,rg-orc,rg-nul,lam))
    a=np.array(out)
    m=a.mean(0); sd=a.std(0,ddof=1)
    print(f"p={p} tau={tau}: diff OLS-ridge mean {m[0]:.3f} sd {sd[0]:.3f} (CI {S.tint(a[:,0])[1]:.3f},{S.tint(a[:,0])[2]:.3f}) | OLS-null {m[1]:.3f} | ridge-oracle {m[2]:.3f} | ridge-null {m[3]:.3f} | P(ridge<OLS)={np.mean(a[:,0]>0):.2f} | lam median {np.median(a[:,4]):.1f}, at grid max {np.mean(a[:,4]==S.GRID[-1]):.2f}, at grid min {np.mean(a[:,4]==S.GRID[0]):.2f}")
    return a[:,0]
a50=run(50,.15,7); a10=run(10,.15,7)
# matched total signal (p*tau^2 = 1.125) at p=10
a10m=run(10,np.sqrt(1.125/10),7)
# power of H1 under a smaller true advantage: what effect size would be inconclusive?
for p,tau in [(50,.15)]:
    se=a50.std(ddof=1)/np.sqrt(300); print("H1 SE",se,"halfwidth",S.stats.t.ppf(.9875,299)*se)
se=np.sqrt(a50.var(ddof=1)/300+a10.var(ddof=1)/300); print("H2 SE",se,"halfwidth",2.2414*se)
