# Pilot on seeds 1000+ (outside main data). Mirrors run_main.py, smaller GT (2^24), plus diagnostics.
import sys, json, os; sys.path.insert(0,'/tmp/rv_zeiaoy/fvtfy'); import numpy as np, harness as h
from scipy import stats
FAM=sys.argv[1]; NM=int(sys.argv[2]); R=10; B=1<<14
os.makedirs("results",exist_ok=True); out=open(f"results/{FAM}.jsonl","w"); diag=open(f"diag_{FAM}.jsonl","w")
def grad_is_fix(model, delta, B, rng, steps=100, lr=0.1):
    # same as harness but starts from a random point so ReLU gradient is non-zero
    x = rng.standard_normal(16); mom=np.zeros(16); vel=np.zeros(16)
    for t in range(1,steps+1):
        d,g=model.d_and_grad(x); grad=h.sigmoid(-(d-delta))*g-x
        mom=0.9*mom+0.1*grad; vel=0.999*vel+0.001*grad**2
        x=x+lr*(mom/(1-0.9**t))/(np.sqrt(vel/(1-0.999**t))+1e-8)
    X=x+rng.standard_normal((B-steps,16)); logw=-0.5*(X**2).sum(1)+0.5*((X-x)**2).sum(1)
    return float((h.sigmoid(model.d(X)-delta)*np.exp(logw)).mean())
for seed in range(1000,1000+NM):
    m=h.MLPModel(FAM,seed)
    hist,pc=h.ground_truth_hist(m,n_log2=24,chunks=8,seed=seed)
    c=h.BIN_LO+(np.arange(h.NBIN)+.5)*800/h.NBIN; tot=hist.sum(0); mu=(tot*c).sum()/tot.sum(); sd=np.sqrt((tot*(c-mu)**2).sum()/tot.sum())
    sk=(tot*((c-mu)/sd)**3).sum()/tot.sum(); ku=(tot*((c-mu)/sd)**4).sum()/tot.sum()-3
    trng=np.random.default_rng([h.MASTER_SEED,seed,7]); logp=trng.uniform(np.log10(3e-6),-3,6)
    for j,lp in enumerate(logp):
        delta=h.delta_for_p(hist,pc,10**lp); p,se=h.p_from_hist(hist,pc,delta)
        # fraction of p contributed from d within 2 of delta vs bulk
        rec={"key":f"{FAM}-{seed}-{j}","seed":seed,"p":p,"se":se,"excluded":bool(se/p>0.15),"delta":delta,"est":{}}
        for ei,(name,fn) in enumerate(list(h.ESTIMATORS.items())+[("grad_is_fix",grad_is_fix)]):
            vals=[]
            for r in range(R):
                rng=np.random.default_rng([h.MASTER_SEED,seed,j,ei,r]); vals.append(float(fn(m,delta,B,rng)))
            rec["est"][name]=vals
        # where would the Gaussian put delta: z-score of delta under the fitted normal vs true tail quantile
        pg=stats.norm.sf((delta-mu)/sd)
        rec["diag"]={"mu":mu,"sd":sd,"skew":sk,"exkurt":ku,"gauss_tail_at_delta":pg}
        out.write(json.dumps(rec)+"\n"); out.flush()
    diag.write(json.dumps({"seed":seed,"mu":mu,"sd":sd,"skew":sk,"exkurt":ku})+"\n"); diag.flush()
    print(FAM,seed,round(mu,2),round(sd,2),round(sk,2),round(ku,2),flush=True)
