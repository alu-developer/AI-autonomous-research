import sys, importlib.util, numpy as np
from scipy import stats
spec = importlib.util.spec_from_file_location("study", "/tmp/rv_0a2e4a/ljwuu/study.py"); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
# 1. code as written (pilot): seeds per replicate
outs = np.array([S.replicate(np.random.default_rng([20261203, 1])) for r in range(20)])
print("code-as-written pilot: unique diffs", np.unique(outs[:,0]), "sd", outs[:,0].std(ddof=1))
# 2. corrected seeding, pilot seeds [20261203, rep, 1]
def run(noise, ntr=200, R=20, tag=1, ks=(1,15)):
    S.NOISE = noise; S.N_TRAIN = ntr
    o = np.array([S.replicate(np.random.default_rng([20261203, r, tag])) for r in range(R)])
    d=o[:,0]; m=d.mean(); se=d.std(ddof=1)/np.sqrt(R); q=stats.t.ppf(0.9875,R-1)
    return m, m-q*se, m+q*se, o[:,1].mean(), o[:,2].mean(), d.std(ddof=1)
for nz in [0.05, 0.1, 0.2, 0.3, 0.4]:
    m,lo,hi,a1,a15,sd = run(nz)
    print(f"noise {nz}: acc1 {a1:.4f} acc15 {a15:.4f} diff {m:+.4f} CI[{lo:+.4f},{hi:+.4f}] sd {sd:.4f}")
