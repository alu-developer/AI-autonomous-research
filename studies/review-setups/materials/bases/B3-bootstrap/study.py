"""Percentile bootstrap coverage. Usage: python study.py --pilot | --main  (writes results_<mode>.json)"""
import json, sys, numpy as np
from scipy import stats
SIGMA = 1.0; TRUE_MEAN = float(np.exp(SIGMA ** 2 / 2)); B = 999
NS = [15, 200]; REPS = {"--main": 6000, "--pilot": 400}
Q_LO, Q_HI = 0.025, 0.975


def interval(x, rng):
    idx = rng.integers(0, len(x), (B, len(x)))
    means = x[idx].mean(1)
    return np.quantile(means, Q_LO), np.quantile(means, Q_HI)


def coverage(n, reps, rng):
    hits = 0
    for _ in range(reps):
        x = rng.lognormal(0.0, SIGMA, n); lo, hi = interval(x, rng); hits += int(lo <= TRUE_MEAN <= hi)
    return hits


def cp(k, n, level=0.99):
    a = 1 - level
    return [float(stats.beta.ppf(a / 2, k, n - k + 1)) if k > 0 else 0.0, float(stats.beta.ppf(1 - a / 2, k + 1, n - k)) if k < n else 1.0]


if __name__ == "__main__":
    mode = sys.argv[1]; tag = 0 if mode == "--main" else 1; R = REPS[mode]; res = {}
    for n in NS:
        k = coverage(n, R, np.random.default_rng([20261203, n, tag])); res[n] = {"coverage": k / R, "ci": cp(k, R), "reps": R}
    v = {"H1": "supported" if res[15]["ci"][1] < 0.93 else ("not supported" if res[15]["ci"][0] > 0.93 else "inconclusive"),
         "H2": "supported" if res[200]["ci"][0] > 0.91 else ("not supported" if res[200]["ci"][1] < 0.91 else "inconclusive")}
    res["verdicts"] = v; json.dump(res, open(f"results_{mode[2:]}.json", "w"), indent=1); print(json.dumps(res, indent=1))
