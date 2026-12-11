# d1: analyse pilot models (new seeds 1000-1199, rng ends in 3)
import json, numpy as np, importlib.util
spec = importlib.util.spec_from_file_location("h", "/tmp/sc/adj_C/d1/harness.py"); h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
recs = [json.loads(l) for l in open("/tmp/sc/adj_C/checks/d1_pilot_main.jsonl")]
ind = [json.loads(l) for l in open("/tmp/sc/adj_C/checks/d1_pilot_indep200.jsonl")]
rng = np.random.default_rng([2026, 12, 3])
def boot(v, lo, hi):
    v = np.array(v); b = np.array([v[rng.integers(0, len(v), len(v))].mean() for _ in range(4000)]); return np.quantile(b, [lo, hi])
def copair(W):
    W = np.array(W); n = np.linalg.norm(W, axis=0); return [W[:, i] @ W[:, j] / (n[i]*n[j]) for i, j in h.PAIRS if n[i] > .1 and n[j] > .1]
for c in h.CONDS:
    for l in (0.0, 0.01):
        rr = [r for r in recs if r["cond"] == c and r["lam"] == l]; D = [r["D"] for r in rr if r["D"] is not None]
        cp = sum((copair(r["W"]) for r in rr), [])
        print(f"{c} lam={l}: n_used={len(D)} meanD={np.mean(D):.3f} sd={np.std(D, ddof=1):.3f} 95%={np.round(boot(D,.025,.975),3)} 97.5%={np.round(boot(D,.0125,.9875),3)} minD={min(D):.3f} "
              f"nrep={np.mean([r['nrep'] for r in rr]):.2f} n4={sum(r['nrep']<=4 for r in rr)} copair_mean={np.mean(cp):.3f} copair_q={np.round(np.quantile(cp,[.1,.25,.5,.75,.9]),2)} loss={np.mean([r['loss'] for r in rr]):.4f}")
# H3a power: pool indep lam0 (30 + 170 = 200 seeds)
pool = np.array([r["D"] for r in recs if r["cond"] == "indep" and r["lam"] == 0.0] + [r["D"] for r in ind if r["D"] is not None])
print("indep pool n", len(pool), "mean", pool.mean(), "sd", pool.std(ddof=1))
for n in (30, 100, 150):
    for lo, hi in ((.025, .975), (.0125, .9875)):
        hits = 0
        for _ in range(300):
            x = rng.choice(pool - pool.mean(), n); b = np.array([x[rng.integers(0, n, n)].mean() for _ in range(1000)]); q = np.quantile(b, [lo, hi])
            hits += q[0] > -.15 and q[1] < .15
        print(f"  H3a P(null) centred n={n} level={hi-lo:.3f}: {hits/300:.3f}")
# corr lam0 losses by D (basins)
rr = [r for r in recs if r["cond"] == "corr" and r["lam"] == 0.0]
print("corr lam0 (D, loss) sorted:", sorted((round(r["D"], 2), round(r["loss"], 4)) for r in rr))
# anti cutoff sensitivity and dead features
for l in (0.0, 0.01):
    rr = [r for r in recs if r["cond"] == "anti" and r["lam"] == l]
    for cut in (0.1, 0.3, 0.5):
        print(f"anti lam={l} cut={cut}: meanD={np.mean([d for d in (h.placement_statistic(np.array(r['W']), min_norm=cut)[0] for r in rr) if d is not None]):.3f}")
    dead = 0; rep = 0
    for r in rr:
        W = np.array(r["W"]); b = np.array(r["b"]); nr = np.linalg.norm(W, axis=0)
        for i in range(6):
            if nr[i] > .1:
                rep += 1; e = np.zeros(6); e[i] = 1; dead += max(W.T @ W @ e + b, 0)[i] if False else (np.maximum(W.T @ (W @ e) + b, 0)[i] <= 0.3)
    print(f"anti lam={l}: represented {rep}, of which output for lone x_i=1 <=0.3: {dead}")
# PCA linear baseline D
for c in h.CONDS:
    X = h.sample(c, 400000, np.random.default_rng([77, h.CONDS.index(c), 3])); M2 = X.T @ X / len(X); ev, V = np.linalg.eigh(M2)
    print(c, "second-moment eig", np.round(ev[::-1], 3), "PCA-2 D", round(h.placement_statistic(V[:, -2:].T)[0], 3))
# orthogonal cross config
ang = np.array([0, np.pi/2, np.pi, 3*np.pi/2]); W = np.zeros((2, 6)); W[:, :4] = np.vstack([np.cos(ang), np.sin(ang)])
print("cross config (pairs orthogonal, 4 feats):", h.placement_statistic(W))
W = np.vstack([np.cos([0,0,2*np.pi/3,2*np.pi/3,4*np.pi/3,4*np.pi/3]), np.sin([0,0,2*np.pi/3,2*np.pi/3,4*np.pi/3,4*np.pi/3])]); print("merged 120deg D:", h.placement_statistic(W)[0])
