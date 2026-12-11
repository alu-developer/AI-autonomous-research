import sys, json, numpy as np
sys.path.insert(0, "/tmp/rv_sbwtqs/sazyx"); import harness as h
R=json.load(open("pilot.json"))
# 1. distributions
for c in ("corr","anti","indep"):
  for l in (0.0,0.01):
    D=np.array([x["D"] for x in R if x["cond"]==c and x["lam"]==l])
    print(c,l,"D quantiles 0,10,50,90,100:",np.round(np.quantile(D,[0,.1,.5,.9,1]),3))
# 2. norm-threshold vs functional representation
for c in ("indep","corr","anti"):
  for l in (0.0,0.01):
    mm=0;tot=0;models=0
    for x in R:
      if x["cond"]!=c or x["lam"]!=l: continue
      n=np.linalg.norm(np.array(x["W"]),axis=0); rep=n>0.1; f=np.array(x["diag"])>0.3
      mm+=(rep&~f).sum(); tot+=rep.sum(); models+= (rep!=f).any()
    print(c,l,"features norm>0.1 but output(x_i=1)<=0.3:",mm,"of",tot,"; models affected",models,"/30")
# 3. PCA / linear baseline (no superposition, no ReLU): top-2 eigvecs of second moment
rng=np.random.default_rng(5)
for c in h.CONDS:
  X=h.sample(c,400000,rng); S=X.T@X/len(X); ev,V=np.linalg.eigh(S); W=(V[:,-2:]*1).T
  print(c,"eigvals",np.round(ev[::-1],4),"PCA-W D=",h.placement_statistic(W,min_norm=0.0))
# 4. maximum possible D (3 merged pairs at 120 deg)
ang=np.repeat([0,2*np.pi/3,4*np.pi/3],2); W=np.vstack([np.cos(ang),np.sin(ang)]); print("D max-ish (pairs merged, 120deg):",h.placement_statistic(W))
ang=np.array([0,np.pi,np.pi/3,np.pi+np.pi/3,2*np.pi/3,np.pi+2*np.pi/3]); W=np.vstack([np.cos(ang),np.sin(ang)]); print("D antipodal pairs hexagon:",h.placement_statistic(W))
ang=np.array([0,np.pi/2,np.pi,3*np.pi/2]); W=np.zeros((2,6)); W[:,:4]=np.vstack([np.cos(ang),np.sin(ang)]); print("D co-pairs orthogonal (cross, 4 feats):",h.placement_statistic(W))
