import sys,time; sys.path.insert(0,'/home/user/review-packets/q1'); import numpy as np, harness as h, json
B=1<<14; R=5; out=[]
t0=time.time()
for fam in "DL":
  for seed in range(2000,2008):
    m=h.MLPModel(fam,seed); hist,pc=h.ground_truth_hist(m,n_log2=24,chunks=8,seed=seed)
    p60=h.p_from_hist(hist,pc,60.0)[0]
    trng=np.random.default_rng([h.MASTER_SEED,seed,7]); logp=trng.uniform(np.log10(3e-6),np.log10(1e-3),6)
    for j,lp in enumerate(logp):
      delta=h.delta_for_p(hist,pc,10**lp); p,se=h.p_from_hist(hist,pc,delta)
      rec={"fam":fam,"seed":seed,"target":lp,"delta":delta,"p":p,"relse":se/p if p>0 else None,"p_at_60":p60,"est":{}}
      for ei,(n,fn) in enumerate(h.ESTIMATORS.items()):
        rec["est"][n]=[fn(m,delta,B,np.random.default_rng([2000,seed,j,ei,r])) for r in range(R)]
      out.append(rec)
    print(fam,seed,"done %.0fs"%(time.time()-t0),"p(delta=60)=%.2e"%p60,flush=True)
json.dump(out,open("pilot.json","w"))
