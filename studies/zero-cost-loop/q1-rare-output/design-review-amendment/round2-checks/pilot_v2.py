import sys, json, time, numpy as np, harness as h
from run_main_v2 import delta_for_p_wide, EST
fam, seed = sys.argv[1], int(sys.argv[2]); R = int(sys.argv[3]) if len(sys.argv) > 3 else 5
m = h.MLPModel(fam, seed); t0 = time.time()
hist, pc = h.ground_truth_hist(m, n_log2=26, chunks=8, seed=seed)
trng = np.random.default_rng([h.MASTER_SEED, seed, 7]); logp = trng.uniform(np.log10(3e-6), np.log10(1e-3), 6)
centers = h.BIN_LO + (np.arange(h.NBIN) + 0.5) * 800 / h.NBIN; tot = hist.sum(0); dmax = centers[tot > 0].max()
out = {"fam": fam, "seed": seed, "dmax": float(dmax), "p60": h.p_from_hist(hist, pc, 60.0)[0], "targets": []}
for j, lp in enumerate(logp):
    dl = delta_for_p_wide(hist, pc, 10 ** lp); p, se = h.p_from_hist(hist, pc, dl)
    d_old = h.delta_for_p(hist, pc, 10 ** lp)
    # number of samples with d > delta
    nabove = float(tot[centers > dl].sum())
    rec = {"j": j, "pstar": 10 ** lp, "delta": dl, "delta_old": d_old, "p": p, "relse": se / p, "n_above": nabove, "excl": se / p > 0.15}
    for ei, (name, fn) in enumerate(EST.items()):
        m.calls = 0
        vals = [float(fn(m, dl, 1 << 14, np.random.default_rng([h.MASTER_SEED, seed, j, ei, r] + ([2] if name == "grad_is" else [])))) for r in range(R)]
        assert m.calls == R * (1 << 14), (name, m.calls)
        rec[name] = float(np.median(np.abs(np.log10(np.maximum(vals, 1e-12)) - np.log10(p))))
    out["targets"].append(rec)
out["sec"] = time.time() - t0
print(json.dumps(out))
