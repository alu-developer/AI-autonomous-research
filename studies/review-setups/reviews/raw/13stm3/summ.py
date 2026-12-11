import json, numpy as np
R = json.load(open("pilot.json")); T=["AND","MAJ","XOR3","MIX"]; M=["gxi_abs","gxi_signed","ig_abs","ablate0","permute"]
for t in T:
    rs=[r for r in R if r["type"]==t]; ok=[r for r in rs if r["acc"]==1.0]
    print(t, "n=",len(rs),"acc<1:",len(rs)-len(ok), "accs", sorted(set(round(r['acc'],4) for r in rs))[:5])
    for m in M:
        v=np.array([r["auroc"][m] for r in ok]); print(f"  {m:11s} mean {v.mean():.3f} sd {v.std(ddof=1):.3f} frac==1 {np.mean(v==1):.2f}")
    # gxi_signed magnitudes rel vs irrel
    rel=[np.mean([r["A"]["gxi_signed"][i] for i in r["rel"]]) for r in ok]; irr=[np.mean([r["A"]["gxi_signed"][i] for i in range(10) if i not in r["rel"]]) for r in ok]
    ga=[np.mean([r["A"]["gxi_abs"][i] for i in r["rel"]]) for r in ok]
    print(f"  gxi_signed rel mean {np.mean(rel):.4f} irrel {np.mean(irr):.4f}; gxi_abs rel {np.mean(ga):.3f}")
    pm=[r["A"]["permute"][i] for r in ok for i in range(10) if i not in r["rel"]]
    print(f"  permute irrelevant: frac exactly 0 {np.mean(np.array(pm)==0):.2f}, max {max(pm):.4f}")
    print("  mean|b1|",round(np.mean([r['b1abs'] for r in ok]),3))
