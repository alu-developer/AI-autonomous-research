import json, sys, numpy as np
R=[json.loads(l) for l in open(sys.argv[1])]
M=["gxi_abs","gxi_signed","ig_abs","ablate0","permute"]
for t in ["AND","MAJ","XOR3","MIX"]:
    rs=[r for r in R if r["type"]==t]; ok=[r for r in rs if r["acc"]==1.0]
    print(t, "n",len(rs),"excluded",len(rs)-len(ok), "min margin median", np.median([r["min_margin"] for r in rs]).round(2))
    for m in M:
        a=np.array([r["auroc"][m] for r in ok]); print(f"  {m:11s} mean {a.mean():.3f} sd {a.std():.3f} frac==1 {np.mean(a==1):.2f} min {a.min():.2f}")
