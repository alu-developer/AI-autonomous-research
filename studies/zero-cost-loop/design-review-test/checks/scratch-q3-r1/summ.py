import json, numpy as np, harness as h
R=json.load(open("pilot.json"))
rng=np.random.default_rng(5)
for c in h.CONDS:
  for l in (0.0,0.01):
    rs=[r for r in R if r["cond"]==c and r["lam"]==l]
    D=np.array([r["D"] for r in rs if r["D"] is not None])
    ns=[r["n"] for r in rs]
    boot=[D[rng.integers(0,len(D),len(D))].mean() for _ in range(4000)]
    co=[];ot=[]
    for r in rs:
      W=np.array(r["W"]); nm=np.linalg.norm(W,axis=0)
      cs=lambda i,j: W[:,i]@W[:,j]/nm[i]/nm[j]
      co+= [cs(i,j) for i,j in h.PAIRS if nm[i]>.1 and nm[j]>.1]
    print(f"{c:5s} lam={l}: nused={len(D)} meanD={D.mean():+.3f} sd={D.std(ddof=1):.3f} CI95=[{np.quantile(boot,.025):+.3f},{np.quantile(boot,.975):+.3f}] CI97.5=[{np.quantile(boot,.0125):+.3f},{np.quantile(boot,.9875):+.3f}] nrep={np.bincount(ns,minlength=7)} meanco-cos={np.mean(co):+.3f} loss={np.mean([r['loss'] for r in rs]):.4f}")
