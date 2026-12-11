import json, numpy as np, sys
recs=[json.loads(l) for l in open(sys.argv[1] if len(sys.argv)>1 else "pilot.jsonl")]
rng=np.random.default_rng(1)
def boot(v,q=(.025,.975)):
    v=np.array(v); b=v[rng.integers(0,len(v),(10000,len(v)))].mean(1); return np.quantile(b,q)
for c in ("indep","corr","anti"):
  for l in (0.0,0.01):
    rs=[r for r in recs if r["cond"]==c and r["lam"]==l]
    D=[r["D"] for r in rs if r["D"] is not None]
    norms=np.array([np.linalg.norm(np.array(r["W"]),axis=0) for r in rs])
    print(f"{c:5s} lam={l:<5} nused={len(D)} meanD={np.mean(D):+.3f} sd={np.std(D,ddof=1):.3f} 95%={np.round(boot(D),3)} 97.5%={np.round(boot(D,(.0125,.9875)),3)} nrep={np.mean([r['n'] for r in rs]):.2f} loss={np.mean([r['loss'] for r in rs]):.4f} norm_min/med/max={norms.min():.2f}/{np.median(norms):.2f}/{norms.max():.2f} frac_norm<0.3={np.mean(norms<0.3):.2f}")
