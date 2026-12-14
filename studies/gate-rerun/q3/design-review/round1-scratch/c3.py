import sys, json, numpy as np
sys.path.insert(0,'.'); import analysis_q3_rerun as A
out=json.load(open("/tmp/rv/kq7m/scratch/pilot_indep0.json"))
d=np.array([r["D"] for r in out]); sd=d.std(ddof=1)
for n in (600,2000,6000): print(n,"97.5%% half-width ~ %.4f"%(2.498*sd/n**.5))
rng=np.random.default_rng(5)
for n in (300,600,1000,6000):
  for shift_to in (0.0,-0.10,-0.15):
    res={}
    for k in range(200):
        v=rng.choice(d-d.mean()+shift_to,n)
        i0=A._ci(v,rng,1000)
        h="null" if (i0[1]>-0.15 and i0[2]<0.15) else "artifact" if (i0[1]>0.15 or i0[2]<-0.15) else "inconclusive"
        res[h]=res.get(h,0)+1
    print(f"n={n} true mean={shift_to:+.2f}: {res}")
