import json, numpy as np, harness as h
recs=json.load(open('pilot.json'))
rng=np.random.default_rng(1)
def boot(v,q):
    v=np.array(v); b=np.array([v[rng.integers(0,len(v),len(v))].mean() for _ in range(5000)]); return np.quantile(b,q)
for cond in h.CONDS:
  for lam in (0.0,0.01):
    R=[r for r in recs if r['cond']==cond and r['lam']==lam]
    D=[r['D'] for r in R if r['D'] is not None]
    ns=[r['n'] for r in R]
    cop=[];oth=[];norms=[]
    for r in R:
        W=np.array(r['W']); nr=np.linalg.norm(W,axis=0); norms.append(nr)
        C=(W.T@W)/np.outer(nr,nr)
        cop+= [C[i,j] for i,j in h.PAIRS]; oth+=[C[i,j] for i,j in h.ALL_PAIRS if (i,j) not in h.PAIRS]
    norms=np.array(norms)
    print(f"{cond:5s} lam={lam}: used {len(D)}/30 meanD={np.mean(D):+.3f} sd={np.std(D,ddof=1):.3f} min={np.min(D):+.2f} max={np.max(D):+.2f} 95%CI={boot(D,[.025,.975]).round(3)} 97.5%CI={boot(D,[.0125,.9875]).round(3)} nrep mean={np.mean(ns):.2f} dist={np.bincount(ns,minlength=7)} loss={np.mean([r['loss'] for r in R]):.4f}")
    print(f"   co-pair cos: mean {np.mean(cop):+.3f} hist(-1..1,8)={np.histogram(cop,bins=8,range=(-1,1))[0]}  other cos mean {np.mean(oth):+.3f}  colnorm median {np.median(norms):.2f} min {norms.min():.3f}")
