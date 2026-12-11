# d1: decompose D into co-pair mean and other-pair mean per model (corr), lam 0 vs 0.01
import json, numpy as np
P = [(0,1),(2,3),(4,5)]; A = [(i,j) for i in range(6) for j in range(i+1,6)]
recs = [json.loads(l) for l in open("/tmp/sc/adj_C/checks/d1_pilot_main.jsonl")]
for c in ("corr", "anti"):
  for l in (0.0, 0.01):
    co, ot = [], []
    for r in recs:
        if r["cond"] != c or r["lam"] != l: continue
        W = np.array(r["W"]); n = np.linalg.norm(W, axis=0); rep = n > .1; cs = lambda i, j: W[:, i] @ W[:, j] / (n[i]*n[j])
        co.append(np.mean([cs(i,j) for i,j in P if rep[i] and rep[j]])); ot.append(np.mean([cs(i,j) for i,j in A if (i,j) not in P and rep[i] and rep[j]]))
    print(c, l, "co-pair mean", round(np.mean(co),3), "other mean", round(np.mean(ot),3), "D", round(np.mean(co)-np.mean(ot),3))
