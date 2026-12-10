import sys, time, json, numpy as np
sys.path.insert(0, "/home/user/review-packets/q2")
import harness as h
N = int(sys.argv[1]); out = []
t0 = time.time()
for ft in h.TYPES:
    for seed in range(2000, 2000 + N):
        rel, y = h.make_task(ft, seed); net, acc = h.train(y, seed)
        r = {"type": ft, "seed": seed, "acc": acc}
        A = h.attributions(net, y, seed)
        r["auroc"] = {m: h.auroc(A[m], rel) for m in h.METHODS}
        r["raw_signed_rel"] = [float(A["gxi_signed"][i]) for i in rel]
        r["raw_signed_irr"] = float(np.mean([A["gxi_signed"][i] for i in range(10) if i not in rel]))
        r["mean_grad_rel"] = [float(abs(net.grad(h.X_ALL)[:, i].mean())) for i in rel]
        r["b1norm"] = float(np.abs(net.b1).mean()); r["b2"] = net.b2
        r["perm_irr"] = [float(A["permute"][i]) for i in range(10) if i not in rel]
        out.append(r)
print("time", time.time() - t0)
json.dump(out, open(f"pilot_{N}.json", "w"))
for ft in h.TYPES:
    rs = [r for r in out if r["type"] == ft]
    print(ft, "acc<1:", sum(r["acc"] < 1 for r in rs), "/", len(rs))
    for m in h.METHODS:
        v = np.array([r["auroc"][m] for r in rs]); print(f"   {m:11s} mean {v.mean():.3f} sd {v.std(ddof=1):.3f} min {v.min():.3f} frac==1 {np.mean(v==1):.2f}")
    print("   signed raw rel", np.mean([np.mean(r["raw_signed_rel"]) for r in rs]).round(4), "irr", np.mean([r["raw_signed_irr"] for r in rs]).round(4),
          "| |mean grad| rel", np.mean([np.mean(r["mean_grad_rel"]) for r in rs]).round(3), "| mean|b1|", np.mean([r["b1norm"] for r in rs]).round(3),
          "| perm irr max", np.max([max(r["perm_irr"]) for r in rs]))
