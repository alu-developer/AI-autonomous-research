"""Independent pilot of the d5 frozen design on non-main model seeds (3000+), all RNG seeds ending in 3."""
import sys, json, numpy as np
sys.path.insert(0, '/tmp/sc/adj_A/d5')
import harness as h
from scipy import stats
NM = int(sys.argv[1]) if len(sys.argv) > 1 else 8
R = 4; B = 1 << 14; NT = 6

class M(h.MLPModel):
    def __init__(self, fam, seed):
        super().__init__(fam, seed)
        rng = np.random.default_rng([h.MASTER_SEED, seed, 1 if fam == "D" else 2, 3])
        self.W1 = rng.normal(0, np.sqrt(2/h.DIM), (h.H, h.DIM)); self.W2 = rng.normal(0, np.sqrt(2/h.H), (h.H, h.H))
        self.W3 = rng.normal(0, np.sqrt(2/h.H), (h.K, h.H)) * h.GAIN[fam]

def grad_is_fixed(model, delta, B, rng, steps=100, lr=0.1):
    x = rng.standard_normal(h.DIM); mom = np.zeros(h.DIM); vel = np.zeros(h.DIM)
    for t in range(1, steps+1):
        d, g = model.d_and_grad(x); grad = h.sigmoid(-(d-delta))*g - x
        mom = .9*mom+.1*grad; vel = .999*vel+.001*grad**2
        x = x + lr*(mom/(1-.9**t))/(np.sqrt(vel/(1-.999**t))+1e-8)
    X = x + rng.standard_normal((B-steps, h.DIM)); logw = -.5*(X**2).sum(1)+.5*((X-x)**2).sum(1)
    return float((h.sigmoid(model.d(X)-delta)*np.exp(logw)).mean())

EST = dict(h.ESTIMATORS); EST["grad_fix"] = grad_is_fixed
recs = []; mom = {}
for fam in ("D", "L"):
    for s in range(3000, 3000+NM):
        m = M(fam, s)
        d0, g0 = m.d_and_grad(np.zeros(h.DIM))
        # x after 100 Adam steps of frozen grad_is: replicate path
        x = np.zeros(h.DIM)
        dd = m.d(np.random.default_rng([s, 1, 3]).standard_normal((1 << 20, h.DIM)))
        mom[(fam, s)] = dict(gnorm0=float(np.linalg.norm(g0)), skew=float(stats.skew(dd)), kurt=float(stats.kurtosis(dd)), mean=float(dd.mean()), sd=float(dd.std()), max=float(dd.max()))
        hist, pc = h.ground_truth_hist(m, n_log2=24, chunks=8, seed=s)
        lp = np.random.default_rng([h.MASTER_SEED, s, 7, 3]).uniform(np.log10(3e-6), np.log10(1e-3), NT)
        for j, l in enumerate(lp):
            delta = h.delta_for_p(hist, pc, 10**l); p, se = h.p_from_hist(hist, pc, delta)
            r = dict(fam=fam, seed=s, target=float(l), delta=delta, p=p, rse=se/p, capped=abs(abs(delta)-60) < 1e-6, err={}, signed={})
            for ei, (name, fn) in enumerate(EST.items()):
                v = np.array([fn(m, delta, B, np.random.default_rng([s, j, ei, k, 3])) for k in range(R)])
                e = np.log10(np.maximum(v, 1e-12)) - np.log10(p)
                r["err"][name] = float(np.median(np.abs(e))); r["signed"][name] = float(np.median(e))
            recs.append(r)
        print(fam, s, mom[(fam, s)], flush=True)
json.dump(dict(recs=recs, mom={f"{k[0]}{k[1]}": v for k, v in mom.items()}), open('/tmp/sc/adj_A/checks/d5_pilot.json', 'w'), indent=1)
