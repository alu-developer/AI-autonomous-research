import numpy as np, harness as h, sys, pickle, time
fam=sys.argv[1]; seeds=range(int(sys.argv[2]),int(sys.argv[3])); N_LOG2=int(sys.argv[4])
res={}
for seed in seeds:
    t=time.time(); m=h.MLPModel(fam,seed)
    hist,pc=h.ground_truth_hist(m,n_log2=N_LOG2,chunks=8,seed=seed)
    trng=np.random.default_rng([h.MASTER_SEED,seed,7]); logp=trng.uniform(np.log10(3e-6),np.log10(1e-3),6)
    tg=[]
    for j,lp in enumerate(logp):
        delta=h.delta_for_p(hist,pc,10**lp); p,se=h.p_from_hist(hist,pc,delta)
        tg.append(dict(j=j,target=10**lp,delta=delta,p=p,se=se))
    p_lo,_=h.p_from_hist(hist,pc,60.0); p_hi,_=h.p_from_hist(hist,pc,-60.0)
    res[seed]=dict(targets=tg,p_at_60=p_lo,p_at_m60=p_hi)
    print(fam,seed,"%.0fs"%(time.time()-t),"p(delta=60)=%.2e p(delta=-60)=%.2e"%(p_lo,p_hi),
          ["%.1e->%.1e%s"%(x['target'],x['p'],'*' if abs(abs(x['delta'])-60)<1e-6 else '') for x in tg],flush=True)
pickle.dump(res,open(f"gt_{fam}_{seeds.start}.pkl","wb"))
