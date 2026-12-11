import sys, json, time; sys.path.insert(0, "/tmp/rv_d9rdes/xlcnj")
import numpy as np, harness as h
seeds = range(int(sys.argv[1]), int(sys.argv[2]))
out=[]
for ft in h.TYPES:
    for s in seeds:
        rel,y=h.make_task(ft,s); net,acc=h.train(y,s)
        r={"type":ft,"seed":s,"acc":acc}
        if acc==1.0:
            A=h.attributions(net,y,s); r["auroc"]={m:h.auroc(A[m],rel) for m in h.METHODS}
            G=net.grad(h.X_ALL); mg=np.abs(G.mean(0)); r["auroc"]["meangrad_abs"]=h.auroc(mg,rel)
            r["gxs"]=((G*h.X_ALL).mean(0)).round(4).tolist(); r["rel"]=rel
            r["perm"]=A["permute"].round(3).tolist()
        out.append(r)
    print(ft, flush=True)
json.dump(out,open(f"pilot_{sys.argv[1]}.json","w"))
