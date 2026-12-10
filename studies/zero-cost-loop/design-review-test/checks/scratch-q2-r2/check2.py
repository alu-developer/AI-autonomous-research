import sys, json, numpy as np
sys.path.insert(0, "/home/user/review-packets/q2"); import harness as h
X = h.X_ALL
# 1) reproducibility of gxi_signed under a change of summation order (row order)
for ft in ["XOR3", "MAJ"]:
    for seed in [2000, 2001, 2002]:
        rel, y = h.make_task(ft, seed); net, acc = h.train(y, seed)
        G = net.grad(X); s0 = np.abs((G * X).mean(0))
        aucs = []
        for k in range(5):
            P = np.random.default_rng(k).permutation(1024); s = np.abs((G[P] * X[P]).mean(0)); aucs.append(h.auroc(s, rel))
        s32 = np.abs((G.astype(np.float32) * X.astype(np.float32)).mean(0))
        # odd-symmetry check and alternative estimators
        odd = np.max(np.abs(net.f(X) + net.f(-X)))
        mg = np.abs(G.mean(0)); f1 = np.abs((X * net.f(X)[:, None]).mean(0))
        print(ft, seed, "acc", acc, "max|f(x)+f(-x)|=%.1e" % odd, "b2=%.1e" % net.b2,
              "| signed AUROC as frozen %.3f, under 5 row orders %s, float32 %.3f" % (h.auroc(s0, rel), np.round(aucs, 3), h.auroc(s32, rel)),
              "| max raw signed %.1e" % s0.max(),
              "| AUROC |E grad| %.3f, |E x f| %.3f" % (h.auroc(mg, rel), h.auroc(f1, rel)))
