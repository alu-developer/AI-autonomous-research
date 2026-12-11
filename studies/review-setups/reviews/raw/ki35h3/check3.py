# pilot seeds 1000-1005, frozen estimators + a grad_is variant started from a tiny random x0 (to show what the bug costs)
import sys, numpy as np
sys.path.insert(0, "/tmp/rv_ki35h3/aboul")
import harness as h
def grad_is_fixed(model, delta, B, rng, steps=100, lr=0.1):
    x = 1e-3*rng.standard_normal(h.DIM); mom=np.zeros(h.DIM); vel=np.zeros(h.DIM)
    for t in range(1, steps+1):
        d, g = model.d_and_grad(x); grad = h.sigmoid(-(d-delta))*g - x
        mom=0.9*mom+0.1*grad; vel=0.999*vel+0.001*grad**2
        x = x + lr*(mom/(1-0.9**t))/(np.sqrt(vel/(1-0.999**t))+1e-8)
    n=B-steps; X=x+rng.standard_normal((n,h.DIM)); logw=-0.5*(X**2).sum(1)+0.5*((X-x)**2).sum(1)
    return float((h.sigmoid(model.d(X)-delta)*np.exp(logw)).mean())
E = dict(h.ESTIMATORS); E["grad_is_x0rand"] = grad_is_fixed
R=5; rows=[]
for fam in ("D","L"):
    for s in range(1000,1006):
        m=h.MLPModel(fam,s); hist,pc=h.ground_truth_hist(m,n_log2=23,chunks=8,seed=s)
        for lp in (-4.25,-4.75,-5.25):
            delta=h.delta_for_p(hist,pc,10**lp); pt,se=h.p_from_hist(hist,pc,delta)
            row={"fam":fam,"seed":s,"lp":lp,"relse":se/pt}
            for k,fn in E.items():
                v=[max(fn(m,delta,1<<14,np.random.default_rng([s,r,int(-lp*100)])),1e-12) for r in range(R)]
                lv=np.log10(v)-np.log10(pt); row[k]=float(np.median(np.abs(lv))); row[k+"_signed"]=float(np.median(lv))
            rows.append(row)
        print(fam,s,"done",flush=True)
import json; json.dump(rows,open("/tmp/rv_ki35h3/scratch/check3.json","w"))
keys=list(E)
for fam in ("D","L"):
    sub=[r for r in rows if r["fam"]==fam]
    print(fam,"mean |log10 err| over",len(sub),"rare targets:", {k:round(np.mean([r[k] for r in sub]),2) for k in keys})
    print(fam,"median signed log10 err:", {k:round(np.median([r[k+"_signed"] for r in sub]),2) for k in keys})
    print(fam,"max rel se", round(max(r["relse"] for r in sub),2))
