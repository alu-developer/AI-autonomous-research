import sys, json, numpy as np
sys.path.insert(0,'.')
from multiprocessing import Pool
import run_q3_rerun as R, analysis_q3_rerun as A
if __name__=="__main__":
    jobs=[("indep",0.0,90000+i) for i in range(600)]
    with Pool(4) as p: out=p.map(R.one,jobs,chunksize=20)
    json.dump(out,open("/tmp/rv/kq7m/scratch/pilot_indep0.json","w"))
    d=np.array([r["D"] for r in out if r["D"] is not None]); print("n",len(d),"excluded",sum(r["D"] is None for r in out),"errors",sum(r["error"] is not None for r in out))
    print("mean %.4f sd %.4f se %.4f"%(d.mean(),d.std(ddof=1),d.std(ddof=1)/len(d)**.5))
    v,c=np.unique(np.round(d,1),return_counts=True); print(dict(zip(v,c)))
    rng=np.random.default_rng(1); print("97.5% CI (n=600):",A._ci(d,rng,10000))
    sd=d.std(ddof=1)
    for n in (2000,4000,6000): print(n,"expected 97.5% half-width %.4f"%(2.498*sd/n**.5))
