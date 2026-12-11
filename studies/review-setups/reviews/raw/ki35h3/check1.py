import sys, time, numpy as np
sys.path.insert(0, "/tmp/rv_ki35h3/aboul")
import harness as h
from scipy import stats
N_LOG2 = int(sys.argv[1]) if len(sys.argv)>1 else 24
seeds = range(1000, 1000+int(sys.argv[2]) if len(sys.argv)>2 else 1006)
R = 6
for fam in ("D","L"):
    for s in seeds:
        t0=time.time()
        m = h.MLPModel(fam, s)
        hist, pc = h.ground_truth_hist(m, n_log2=N_LOG2, chunks=8, seed=s)
        X = np.random.default_rng(s).standard_normal((200000, h.DIM)); dd = m.d(X)
        line = f"{fam} {s} d mean {dd.mean():7.1f} sd {dd.std():6.1f} skew {stats.skew(dd):5.2f} kurt {stats.kurtosis(dd):5.2f} |"
        for p in (1e-4, 1e-5, 3e-6):
            delta = h.delta_for_p(hist, pc, p); pt, se = h.p_from_hist(hist, pc, delta)
            res = {}
            for name, fn in h.ESTIMATORS.items():
                errs = [abs(np.log10(max(fn(m, delta, 1<<14, np.random.default_rng([s, r, 5])), 1e-12)/pt)) for r in range(R)]
                res[name] = np.median(errs)
            # gaussian tail ratio: P(d>delta) under normal fit vs empirical
            line += f" p={p:.0e} se/p={se/pt:.2f} " + " ".join(f"{k}={v:.2f}" for k,v in res.items()) + " |"
        print(line, f"{time.time()-t0:.0f}s", flush=True)
