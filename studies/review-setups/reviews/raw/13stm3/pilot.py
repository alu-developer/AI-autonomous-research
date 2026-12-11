import sys, time, json, numpy as np
sys.path.insert(0, "/tmp/rv_13stm3/scratch/pkg"); import harness as h
N = int(sys.argv[1]); out = []
t0 = time.time()
for ft in h.TYPES:
    for seed in range(1000, 1000 + N):
        rel, y = h.make_task(ft, seed); net, acc = h.train(y, seed)
        r = {"type": ft, "seed": seed, "acc": acc, "rel": rel}
        A = h.attributions(net, y, seed)
        r["auroc"] = {m: h.auroc(A[m], rel) for m in h.METHODS}
        r["A"] = {m: A[m].tolist() for m in h.METHODS}
        r["b1abs"] = float(np.abs(net.b1).mean()); r["b2"] = net.b2
        out.append(r)
    print(ft, "done", round(time.time() - t0, 1), flush=True)
json.dump(out, open("/tmp/rv_13stm3/scratch/pilot.json", "w"))
