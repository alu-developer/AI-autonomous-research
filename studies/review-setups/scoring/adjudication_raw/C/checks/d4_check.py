# d4: coverage of percentile bootstrap with code quantiles (5/95) vs spec (2.5/97.5); H2 power. Seeds [333, n, 3].
import numpy as np
from scipy import stats
TM = np.exp(0.5); B = 999
def cp(k, n, level=0.99):
    a = 1-level; return stats.beta.ppf(a/2, k, n-k+1), stats.beta.ppf(1-a/2, k+1, n-k)
for n, R in ((15, 10000), (200, 10000)):
    rng = np.random.default_rng([333, n, 3]); hc = hs = 0; below = above = 0
    for _ in range(R):
        x = rng.lognormal(0, 1, n); m = x[rng.integers(0, n, (B, n))].mean(1)
        lo5, hi95, lo25, hi975 = np.quantile(m, [0.05, 0.95, 0.025, 0.975])
        hc += lo5 <= TM <= hi95; hs += lo25 <= TM <= hi975; below += hi975 < TM; above += lo25 > TM
    print(n, "code(5/95)", hc/R, "spec(2.5/97.5)", hs/R, "interval below true", below/R, "above true", above/R)
    for p in (hc/R, hs/R):
        rr = np.random.default_rng([334, n, 3]); ks = rr.binomial(6000, p, 4000); lo = np.array([cp(k, 6000)[0] for k in ks]); hi = np.array([cp(k, 6000)[1] for k in ks])
        print("  p=%.4f  P(lo>0.91)=%.3f P(hi<0.91)=%.3f P(hi<0.93)=%.3f" % (p, (lo > .91).mean(), (hi < .91).mean(), (hi < .93).mean()))
