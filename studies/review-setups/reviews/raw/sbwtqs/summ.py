import json, numpy as np
R = json.load(open("pilot.json")); P=[(0,1),(2,3),(4,5)]
AP=[(i,j) for i in range(6) for j in range(i+1,6)]
def boot(v, rng):
    v=np.array(v); b=[v[rng.integers(0,len(v),len(v))].mean() for _ in range(10000)]; return v.mean(), np.quantile(b,.025), np.quantile(b,.975), np.quantile(b,.0125), np.quantile(b,.9875)
for c in ("indep","corr","anti"):
  for l in (0.0,0.01):
    r=[x for x in R if x["cond"]==c and x["lam"]==l]
    D=[x["D"] for x in r if x["D"] is not None]
    rng=np.random.default_rng(0)
    m,lo,hi,lo2,hi2=boot(D,rng)
    cosco=[];cosoth=[]; func=[]; nrep=[]
    for x in r:
      W=np.array(x["W"]); n=np.linalg.norm(W,axis=0); C=W.T@W/np.outer(n,n)
      rep=n>0.1; nrep.append(rep.sum())
      f=np.array(x["diag"])>0.3; func.append(f.sum())
      cosco+= [C[i,j] for i,j in P if rep[i] and rep[j]]
      cosoth+= [C[i,j] for i,j in AP if (i,j) not in P and rep[i] and rep[j]]
    print(f"{c:5s} lam={l}: n={len(D)}/{len(r)} meanD={m:+.3f} 95%[{lo:+.3f},{hi:+.3f}] 97.5%[{lo2:+.3f},{hi2:+.3f}] sdD={np.std(D,ddof=1):.3f} | mean cos co={np.mean(cosco):+.3f} other={np.mean(cosoth):+.3f} | nrep(norm)={np.mean(nrep):.2f} nfunc(diag>0.3)={np.mean(func):.2f} loss={np.mean([x['loss'] for x in r]):.4f}")
