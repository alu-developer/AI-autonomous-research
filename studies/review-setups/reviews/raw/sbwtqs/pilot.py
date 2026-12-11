import sys, time, json, numpy as np
sys.path.insert(0, "/tmp/rv_sbwtqs/sazyx"); import harness as h
from multiprocessing import Pool
def job(a):
    cond, lam, seed = a
    W, b, loss = h.train(cond, lam, seed); D, n = h.placement_statistic(W)
    # per-feature functional check: reconstruct single active feature x_i=1
    out = np.maximum(np.eye(6) @ W.T @ W + b, 0); diag = np.diag(out)
    return dict(cond=cond, lam=lam, seed=seed, D=D, n=n, loss=loss, W=W.tolist(), b=b.tolist(), diag=diag.tolist())
if __name__ == "__main__":
    jobs = [(c, l, s) for c in h.CONDS for l in (0.0, 0.01) for s in range(1000, 1000 + int(sys.argv[1]))]
    t = time.time()
    with Pool(4) as p: res = p.map(job, jobs)
    json.dump(res, open("pilot.json", "w")); print("time", time.time() - t)
