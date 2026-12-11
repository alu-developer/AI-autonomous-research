import json, numpy as np
r=json.load(open("pilot.json")); rng=np.random.default_rng(1)
def ci(v,q=.025):
    v=np.array(v); b=[v[rng.integers(0,len(v),len(v))].mean() for _ in range(4000)]; return round(v.mean(),3),round(np.quantile(b,q),3),round(np.quantile(b,1-q),3)
for c in ("indep","corr","anti"):
  for l in (0.0,0.01):
    x=[e for e in r if e["cond"]==c and e["lam"]==l]; D=[e["D"] for e in x if e["D"] is not None]
    print(c,l,"nD",len(D),"sd",round(np.std(D),3) if D else None,"ci95",ci(D) if D else None,"ci97.5",ci(D,.0125) if D else None,
      "nrep",np.bincount([e["n"] for e in x],minlength=7).tolist(),"loss",round(np.mean([e["loss"] for e in x]),4))
# geometry examples
for c in ("corr","anti","indep"):
  for e in [e for e in r if e["cond"]==c and e["lam"]==0][:3]:
    W=np.array(e["W"]); n=np.linalg.norm(W,axis=0); ang=np.degrees(np.arctan2(W[1],W[0]))
    print(c, "norms",n.round(2).tolist(),"ang",ang.round(0).tolist(),"b",np.round(e["b"],2).tolist(),"D",e["D"])
