# d1 pilot: retrain frozen harness on new seeds (1000+), eval rng seed ends in 3
import sys, json, numpy as np, importlib.util, time
spec = importlib.util.spec_from_file_location("h", "/tmp/sc/adj_C/d1/harness.py"); h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
def train(cond, lam, seed, steps=4000, B=1024, lr=0.01):
    rng = np.random.default_rng([h.MASTER_SEED, seed, h.CONDS.index(cond), int(lam * 1e4), 3])
    W = rng.normal(0, 0.5, (h.M, h.N)); b = np.zeros(h.N)
    mW = np.zeros_like(W); vW = np.zeros_like(W); mb = np.zeros(h.N); vb = np.zeros(h.N)
    for t in range(1, steps + 1):
        X = h.sample(cond, B, rng); loss, gW, gb = h.loss_and_grads(W, b, X, lam)
        mW = 0.9*mW + 0.1*gW; vW = 0.999*vW + 0.001*gW**2; mb = 0.9*mb + 0.1*gb; vb = 0.999*vb + 0.001*gb**2
        W = W - lr*(mW/(1-0.9**t))/(np.sqrt(vW/(1-0.999**t))+1e-8); b = b - lr*(mb/(1-0.9**t))/(np.sqrt(vb/(1-0.999**t))+1e-8)
    Xe = h.sample(cond, 20000, np.random.default_rng([h.MASTER_SEED, seed, 7, 3]))
    return W, b, float(h.loss_and_grads(W, b, Xe, 0.0)[0])
cells = sys.argv[1]  # e.g. main or indep200
out = open(f"/tmp/sc/adj_C/checks/d1_pilot_{cells}.jsonl", "w")
if cells == "main":
    todo = [(c, l, s) for c in h.CONDS for l in (0.0, 0.01) for s in range(1000, 1030)]
else:
    todo = [("indep", 0.0, s) for s in range(1030, 1200)]
for c, l, s in todo:
    W, b, loss = train(c, l, s); D, n = h.placement_statistic(W)
    out.write(json.dumps(dict(cond=c, lam=l, seed=s, D=D, nrep=n, loss=loss, W=W.tolist(), b=b.tolist())) + "\n"); out.flush()
