import json, numpy as np, harness as h
recs=json.load(open('pilot.json'))
rng=np.random.default_rng(5)
# 1) collapse in corr: fraction of co-pairs with cos>0.95, and whether output distinguishes pair members
for lam in (0.0,0.01):
    R=[r for r in recs if r['cond']=='corr' and r['lam']==lam]
    cs=[];r_own=[];r_sum=[]
    X=h.sample('corr',20000,np.random.default_rng(99))
    for r in R:
        W=np.array(r['W']);b=np.array(r['b']);nr=np.linalg.norm(W,axis=0)
        out=np.maximum(X@W.T@W+b,0)
        for i,j in h.PAIRS:
            cs.append(W[:,i]@W[:,j]/nr[i]/nr[j])
            m=X[:,i]>0
            r_own.append(np.corrcoef(out[m,i],X[m,i])[0,1]); r_sum.append(np.corrcoef(out[m,i],X[m,j])[0,1])
    cs=np.array(cs)
    print(f"corr lam={lam}: co-pair cos>0.95: {np.mean(cs>0.95):.2f}, >0.99: {np.mean(cs>0.99):.2f}; when active, corr(out_i, x_i)={np.nanmean(r_own):.2f}, corr(out_i, partner x_j)={np.nanmean(r_sum):.2f}")
# 2) D ceiling: 3 merged pairs at 120 deg
ang=np.repeat([0,2.0944,4.1888],2); W=np.vstack([np.cos(ang),np.sin(ang)]); print("D for 3 fully merged pairs at 120deg:",h.placement_statistic(W)[0])
# 3) H3a pass probability under exact null (mean 0) using pilot indep lam0 D distribution, and needed n
D=np.array([r['D'] for r in recs if r['cond']=='indep' and r['lam']==0.0])
for shift_to in (0.0,):
  Dc=D-D.mean()+shift_to
  for n in (30,60,100,150):
    passes95=passes975=0; T=400
    for t in range(T):
        s=rng.choice(Dc,n); b=np.array([s[rng.integers(0,n,n)].mean() for _ in range(1000)])
        lo,hi=np.quantile(b,[.025,.975]); passes95+=(lo>-.15 and hi<.15)
        lo,hi=np.quantile(b,[.0125,.9875]); passes975+=(lo>-.15 and hi<.15)
    print(f"H3a pass prob, true mean 0, sd {Dc.std(ddof=1):.2f}, n={n}: 95%-CI rule {passes95/T:.2f}, 97.5%-CI rule {passes975/T:.2f}")
