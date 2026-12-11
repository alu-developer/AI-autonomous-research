# d3: power of H1 rule at frozen setting; noise sweep; n=50. Seeds [555, ..., 3].
import sys, numpy as np
sys.path.insert(0, "/tmp/sc/adj_C/d3"); import study as s
from scipy import stats
diffs = np.array([s.replicate(np.random.default_rng([555, r, 3]))[0] for r in range(400)])
print("frozen: mean", diffs.mean(), "sd", diffs.std(ddof=1), "min", diffs.min())
q = stats.t.ppf(1-0.0125, 99); rng = np.random.default_rng([556, 3]); v = {"s":0,"n":0,"i":0}
for _ in range(3000):
    x = rng.choice(diffs, 100); m = x.mean(); h = q*x.std(ddof=1)/10
    v["s" if m-h > 0.02 else ("n" if m+h < 0.02 else "i")] += 1
print("resampled 100-rep verdicts", v)
for nz in (0.1, 0.2, 0.3):
    s.NOISE = nz
    d = [s.replicate(np.random.default_rng([557, int(nz*10), r, 3]))[0] for r in range(40)]
    print("noise", nz, "diff", np.mean(d))
s.NOISE = 0.3; s.N_TRAIN = 50
d = [s.replicate(np.random.default_rng([558, r, 3]))[0] for r in range(60)]; print("n=50 diff", np.mean(d))
