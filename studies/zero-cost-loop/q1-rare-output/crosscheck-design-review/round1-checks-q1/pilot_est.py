import numpy as np, harness as h, sys, pickle, json
from rerun_grad_is import est_grad_is_v2
fam=sys.argv[1]; gt=pickle.load(open(f"gt_{fam}_1000.pkl","rb")); R=10; B=1<<14
EST={"naive":h.est_naive,"gld":h.est_gld,"ce_is":h.est_ce_is,"grad_is":h.est_grad_is,
     "grad_is_v2":lambda m,d,B,rng: est_grad_is_v2(m,d,B,rng)[0]}
rows=[]
for seed,g in gt.items():
    m=h.MLPModel(fam,seed)
    for t in g["targets"]:
        if t["se"]/t["p"]>0.15: continue
        row=dict(seed=seed,p=t["p"],delta=t["delta"],clipped=abs(abs(t["delta"])-60)<1e-6)
        for ei,(n,fn) in enumerate(EST.items()):
            v=[max(float(fn(m,t["delta"],B,np.random.default_rng([h.MASTER_SEED,seed,t["j"],ei,r,77]))),1e-12) for r in range(R)]
            err=np.abs(np.log10(v)-np.log10(t["p"])); row[n]=float(np.median(err)); row[n+"_raw"]=v
        rows.append(row)
    print(fam,seed,"done",flush=True)
json.dump(rows,open(f"est_{fam}.json","w"))
