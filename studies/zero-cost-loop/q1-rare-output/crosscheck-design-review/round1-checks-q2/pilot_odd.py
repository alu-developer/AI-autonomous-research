import numpy as np, harness as h, sys, json
out=[]
for ft in h.TYPES:
    for seed in range(1000,1000+int(sys.argv[1])):
        rel,y=h.make_task(ft,seed); net,acc=h.train(y,seed)
        if acc<1: print("excl",ft,seed); continue
        A=h.attributions(net,y,seed)
        f=net.f(h.X_ALL); fm=net.f(-h.X_ALL)
        oddness=np.abs(f+fm).max()
        g=A["gxi_signed"]; ga=A["gxi_abs"]
        rec=dict(ft=ft,seed=seed,b1=float(np.abs(net.b1).max()),b2=abs(net.b2),odd=float(oddness),
          gs_rel=g[rel].tolist(),gs_irr=np.delete(g,rel).tolist(),gamax=float(ga.max()),
          au={m:h.auroc(A[m],rel) for m in h.METHODS})
        for thr in (1e-6,1e-4,1e-3,1e-2):
            gg=g.copy(); gg[gg<thr*ga.max()]=0; rec[f"sens{thr}"]=h.auroc(gg,rel)
        out.append(rec)
json.dump(out,open("pilot_odd.json","w"))
for ft in h.TYPES:
    R=[r for r in out if r["ft"]==ft]
    print(ft,"n",len(R),"max|b1|",max(r["b1"] for r in R),"max|f(x)+f(-x)|",max(r["odd"] for r in R),
      "max gs/gamax", max(max(r["gs_rel"]+r["gs_irr"])/r["gamax"] for r in R))
    for m in h.METHODS: print("  ",m, np.mean([r["au"][m] for r in R]).round(3), "min",min(r["au"][m] for r in R))
    for thr in (1e-6,1e-4,1e-3,1e-2): print("   sens",thr,np.mean([r[f"sens{thr}"] for r in R]).round(3), sorted(set(round(r[f"sens{thr}"],3) for r in R))[:6])
    print("   frac gs_rel>median gs_irr", np.mean([np.mean(np.array(r["gs_rel"])[:,None]>np.array(r["gs_irr"])[None,:]) for r in R]).round(3))
