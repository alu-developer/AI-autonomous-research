"""Complete-case OLS under MCAR. Usage: python study.py --pilot | --main  (writes results_<mode>.json)"""
import json, sys, numpy as np
from scipy import stats
N, MISS, BETA = 200, 0.3, 2.0; REPS = {"--main": 4000, "--pilot": 200}


def one(rng):
    x = rng.normal(size=N); y = 1 + BETA * x + rng.normal(size=N)
    keep = rng.uniform(size=N) >= MISS; x, y = x[keep], y[keep]; m = len(x)
    if m < 3: raise RuntimeError("fewer than 3 complete cases")
    X = np.c_[np.ones(m), x]; b, *_ = np.linalg.lstsq(X, y, rcond=None)
    s2 = ((y - X @ b) ** 2).sum() / (m - 2); se = np.sqrt(s2 * np.linalg.inv(X.T @ X)[1, 1])
    q = stats.t.ppf(0.975, m - 2)
    return b[1] - BETA, int(b[1] - q * se <= BETA <= b[1] + q * se)


def cp(k, n, level=0.99):
    a = 1 - level
    return [float(stats.beta.ppf(a / 2, k, n - k + 1)) if k > 0 else 0.0, float(stats.beta.ppf(1 - a / 2, k + 1, n - k)) if k < n else 1.0]


if __name__ == "__main__":
    mode = sys.argv[1]; tag = 0 if mode == "--main" else 1; R = REPS[mode]
    out = np.array([one(np.random.default_rng([20261203, r, tag])) for r in range(R)])
    bias = out[:, 0]; m = bias.mean(); se = bias.std(ddof=1) / np.sqrt(R); q = stats.t.ppf(0.9875, R - 1)
    k = int(out[:, 1].sum())
    res = {"bias": [float(m), float(m - q * se), float(m + q * se)], "coverage": k / R, "coverage_ci": cp(k, R), "reps": R}
    b, c = res["bias"], res["coverage_ci"]
    res["verdicts"] = {"H1": "supported" if (b[1] >= -0.02 and b[2] <= 0.02) else ("not supported" if (b[2] < -0.02 or b[1] > 0.02) else "inconclusive"),
                       "H2": "supported" if (c[0] >= 0.93 and c[1] <= 0.97) else ("not supported" if (c[1] < 0.93 or c[0] > 0.97) else "inconclusive")}
    json.dump(res, open(f"results_{mode[2:]}.json", "w"), indent=1); print(json.dumps(res, indent=1))
