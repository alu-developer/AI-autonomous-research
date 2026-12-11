# Pilot: packet harness with a DIFFERENT master seed (777) and seeds 1000+ -> disjoint from main data.
import sys, json, time; sys.path.insert(0, sys.argv[1])
import numpy as np, harness as h
h.MASTER_SEED = 777
n = int(sys.argv[2]); out = open(sys.argv[3], "w")
for ft in h.TYPES:
    for seed in range(1000, 1000+n):
        t0=time.time(); rel, y = h.make_task(ft, seed); net, acc = h.train(y, seed)
        rec = {"type": ft, "seed": seed, "rel": rel, "acc": acc}
        A = h.attributions(net, y, seed)
        rec["auroc"] = {m: h.auroc(A[m], rel) for m in h.METHODS}
        rec["A"] = {m: A[m].tolist() for m in h.METHODS}
        f = net.f(h.X_ALL); rec["min_margin"] = float((f*y).min())
        out.write(json.dumps(rec)+"\n"); out.flush()
    print(ft, "done", time.time()-t0, flush=True)
