import json, itertools, numpy as np
recs=[json.loads(l) for l in open("studies/zero-cost-loop/q3-superposition-correlation/results/q3.jsonl")]
def matchings(items):
    if not items: yield []; return
    a=items[0]
    for k in range(1,len(items)):
        b=items[k]; rest=items[1:k]+items[k+1:]
        for m in matchings(rest): yield [(a,b)]+m
M=list(matchings(list(range(6)))); print("n matchings",len(M))
ALL=[(i,j) for i in range(6) for j in range(i+1,6)]
def D(W,pairs):
    W=np.array(W); n=np.linalg.norm(W,axis=0); rep=n>0.1
    cos=lambda i,j: W[:,i]@W[:,j]/(n[i]*n[j])
    co=[cos(i,j) for i,j in pairs if rep[i] and rep[j]]
    ot=[cos(i,j) for i,j in ALL if tuple(sorted((i,j))) not in [tuple(sorted(p)) for p in pairs] and rep[i] and rep[j]]
    if not co or not ot: return None,None,None
    return np.mean(co)-np.mean(ot), np.mean(co), np.mean(ot)
for c in ("indep","corr","anti"):
  for l in (0.0,0.01):
    rs=[r for r in recs if r["cond"]==c and r["lam"]==l]
    d=np.array([r["D"] for r in rs if r["D"] is not None]); nr=[r["n_represented"] for r in rs]
    comp=[D(r["W"],[(0,1),(2,3),(4,5)]) for r in rs]
    co=np.array([x[1] for x in comp if x[1] is not None]); ot=np.array([x[2] for x in comp if x[2] is not None])
    # D under the 14 wrong matchings, averaged per model
    wrong=[np.mean([D(r["W"],m)[0] for m in M if m!=[(0,1),(2,3),(4,5)] and D(r["W"],m)[0] is not None]) for r in rs]
    allm=[np.mean([D(r["W"],m)[0] for m in M if D(r["W"],m)[0] is not None]) for r in rs]
    print(f"{c:5s} lam={l}: n={len(d)} meanD={d.mean():.3f} sd={d.std(ddof=1):.3f} t_vs0={d.mean()/(d.std(ddof=1)/len(d)**.5):.2f} | co_cos={co.mean():.3f} (share>=0.999: {(co>=0.999).mean():.2f}) other_cos={ot.mean():.3f} | n_rep counts={dict(zip(*np.unique(nr,return_counts=True)))} | D wrong-labels mean={np.mean(wrong):.3f} | D avg over all 15 matchings={np.mean(allm):.3f}")
    if c=="indep" and l==0.0: print("  indep0 D values sorted:",np.round(np.sort(d),2))
