import json, numpy as np
rng=np.random.default_rng(7)
D=np.array([d for d in json.load(open("indep_big.json")) if d is not None])
for n in (30,60,100,150,200):
    ok=0
    for _ in range(400):
        v=D[rng.integers(0,len(D),n)]; bt=v[rng.integers(0,n,(2000,n))].mean(1); lo,hi=np.quantile(bt,(.0125,.9875)); ok+=(lo>-.15 and hi<.15)
    print("H3a n=%d power %.2f"%(n,ok/400))
recs=[json.loads(l) for l in open("pilot.jsonl")]
g=lambda c,l: np.array([r["D"] for r in recs if r["cond"]==c and r["lam"]==l and r["D"] is not None])
c0,c1,a0=g("corr",0.0),g("corr",0.01),g("anti",0.0)
s1=s2=s3=0
for _ in range(400):
    x=c0[rng.integers(0,30,30)]; y=c1[rng.integers(0,30,30)]; z=a0[rng.integers(0,30,30)]
    b0=x[rng.integers(0,30,(2000,30))].mean(1); b1=y[rng.integers(0,30,(2000,30))].mean(1); bz=z[rng.integers(0,30,(2000,30))].mean(1)
    s1+=np.quantile(b0,.0125)>0; s2+=np.quantile(b1-b0,.0125)>0; s3+=np.quantile(bz,.9875)<0
print("P(H1 supported)=%.2f P(H2 supported)=%.2f P(H3b negative)=%.2f"%(s1/400,s2/400,s3/400))
print("corr lam0 min D over seeds %.2f; corr lam0.01 min %.2f"%(c0.min(),c1.min()))
