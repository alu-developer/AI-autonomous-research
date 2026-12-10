import sys; sys.path.insert(0,'/home/user/review-packets/q1'); import numpy as np, harness as h, time
t,wg=np.polynomial.hermite_e.hermegauss(80)
def gauss_p(mu,sd,delta): return float((wg*h.sigmoid(mu+sd*t-delta)).sum()/np.sqrt(2*np.pi))
centers=h.BIN_LO+(np.arange(h.NBIN)+0.5)*(h.BIN_HI-h.BIN_LO)/h.NBIN
fam=sys.argv[1]; seeds=[int(s) for s in sys.argv[2].split(',')]; R=int(sys.argv[3])
for seed in seeds:
    m=h.MLPModel(fam,seed); hist,pc=h.ground_truth_hist(m,n_log2=24,chunks=8,seed=seed)
    tot=hist.sum(0); P=tot/tot.sum(); mu=(P*centers).sum(); sd=np.sqrt((P*(centers-mu)**2).sum())
    sk=(P*((centers-mu)/sd)**3).sum(); ku=(P*((centers-mu)/sd)**4).sum()-3
    print(f"{fam} seed {seed}: d mean {mu:.2f} sd {sd:.2f} skew {sk:.2f} exkurt {ku:.2f}")
    for pt in (1e-4,1e-5,3e-6):
        delta=h.delta_for_p(hist,pc,pt); p,se=h.p_from_hist(hist,pc,delta)
        gl=gauss_p(mu,sd,delta)
        line=f"  p*={pt:g} delta={delta:.2f} p={p:.2e} relSE={se/p:.3f} GLD(exact moments) log10err={np.log10(gl/p):+.2f}"
        for name,fn in h.ESTIMATORS.items():
            errs=[abs(np.log10(max(fn(m,delta,1<<14,np.random.default_rng([7,seed,r,len(name)])),1e-12)/p)) for r in range(R)]
            line+=f" {name}={np.median(errs):.2f}"
        print(line,flush=True)
