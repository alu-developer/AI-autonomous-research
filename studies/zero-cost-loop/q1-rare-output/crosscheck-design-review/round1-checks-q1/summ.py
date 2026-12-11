import json, numpy as np
E=["naive","gld","ce_is","grad_is","grad_is_v2"]
rng=np.random.default_rng(0)
for fam in ("D","L"):
    rows=json.load(open(f"est_{fam}.json"))
    logp=np.array([np.log10(r["p"]) for r in rows]); seeds=np.array([r["seed"] for r in rows])
    for i,r in enumerate(rows): r["const"]=abs(logp[seeds!=r["seed"]].mean()-logp[i])
    rare=[r for r in rows if r["p"]<1e-4]
    print(fam,"targets",len(rows),"rare",len(rare),"rare models",len({r['seed'] for r in rare}),"clipped(all)",sum(r["clipped"] for r in rows),"clipped rare",sum(r["clipped"] for r in rare))
    print("  mean rare score:",{e:round(np.mean([r[e] for r in rare]),3) for e in E+["const"]})
    print("  per-model mean grad_is v1 / v2 / naive:",[(s,round(np.mean([r['grad_is'] for r in rare if r['seed']==s]),2),round(np.mean([r['grad_is_v2'] for r in rare if r['seed']==s]),2),round(np.mean([r['naive'] for r in rare if r['seed']==s]),2)) for s in sorted({r['seed'] for r in rare})])
    for a,b in (("naive","grad_is_v2"),("gld","grad_is_v2"),("naive","ce_is"),("const","gld"),("grad_is","grad_is_v2")):
        sd=sorted({r['seed'] for r in rare}); by={s:[r[a]-r[b] for r in rare if r['seed']==s] for s in sd}
        bs=[np.mean([v for s in rng.choice(sd,len(sd)) for v in by[s]]) for _ in range(5000)]
        print(f"  {a}-{b}: mean {np.mean([v for s in sd for v in by[s]]):.3f}  97.5% CI [{np.quantile(bs,.0125):.3f},{np.quantile(bs,.9875):.3f}]")
