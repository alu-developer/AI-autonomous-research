# d5: coverage with code (N-2) vs fixed (m-2); verdict distribution at R=30 (and 200). Seeds [444, r, 3].
import sys, numpy as np
sys.path.insert(0, "/tmp/sc/adj_C/d5"); import study as s
from scipy import stats
def one_fixed(rng):
    N=s.N; x = rng.normal(size=N); y = 1 + 2*x + rng.normal(size=N)
    keep = rng.uniform(size=N) >= s.MISS; x, y = x[keep], y[keep]; m = len(x)
    X = np.c_[np.ones(m), x]; b, *_ = np.linalg.lstsq(X, y, rcond=None)
    s2 = ((y - X@b)**2).sum()/(m-2); se = np.sqrt(s2*np.linalg.inv(X.T@X)[1,1]); q = stats.t.ppf(0.975, m-2)
    return b[1]-2, int(b[1]-q*se <= 2 <= b[1]+q*se)
R = 20000
code = np.array([s.one(np.random.default_rng([444, r, 3])) for r in range(R)])
fix = np.array([one_fixed(np.random.default_rng([444, r, 3])) for r in range(R)])
print("coded: bias", code[:,0].mean(), "sd", code[:,0].std(), "coverage", code[:,1].mean())
print("fixed: coverage", fix[:,1].mean())
def verdicts(arr, Rm, rng, n=2000):
    out = {}
    for _ in range(n):
        x = arr[rng.integers(0, len(arr), Rm)]; bias = x[:,0]; m = bias.mean(); se = bias.std(ddof=1)/np.sqrt(Rm); q = stats.t.ppf(0.9875, Rm-1)
        lo, hi = m-q*se, m+q*se; k = int(x[:,1].sum()); c = s.cp(k, Rm)
        h1 = "sup" if (lo >= -0.02 and hi <= 0.02) else ("not" if (hi < -0.02 or lo > 0.02) else "inc")
        h2 = "sup" if (c[0] >= 0.93 and c[1] <= 0.97) else ("not" if (c[1] < 0.93 or c[0] > 0.97) else "inc")
        out[(h1, h2)] = out.get((h1, h2), 0) + 1
    return out
for Rm in (30, 200):
    print("R", Rm, "coded", verdicts(code, Rm, np.random.default_rng([445, Rm, 3])))
    print("R", Rm, "fixed", verdicts(fix, Rm, np.random.default_rng([446, Rm, 3])))
print("CP k=30/30:", s.cp(30, 30))
