import sys, numpy as np
sys.path.insert(0, "/home/user/review-packets/q2"); import harness as h
X = h.X_ALL
for ft in ["XOR3", "MAJ"]:
    a1, a2, raw = [], [], []
    for seed in range(2000, 2012):
        rel, y = h.make_task(ft, seed); net, _ = h.train(y, seed); G = net.grad(X)
        a1.append(h.auroc(np.abs(G.mean(0)), rel)); a2.append(h.auroc(np.abs((X * net.f(X)[:, None]).mean(0)), rel))
        raw.append(np.abs((G * X).mean(0)).max())
    print(ft, "AUROC |mean grad|: mean %.3f min %.3f" % (np.mean(a1), np.min(a1)), "| AUROC |E[x f]|: mean %.3f min %.3f" % (np.mean(a2), np.min(a2)), "| max gxi_signed raw score over models %.1e" % max(raw))
