"""Ridge (5-fold CV) vs OLS. Usage: python study.py --pilot | --main  (writes results_<mode>.json)"""
import json, sys, numpy as np
from scipy import stats
N_TRAIN, N_TEST, NOISE, TAU = 60, 2000, 1.0, 0.15
P_LIST = [50, 10]
GRID = np.logspace(-6, -3, 25)
REPS = {"--main": 300, "--pilot": 30}
LEVEL = 0.975


def ridge(X, y, lam):
    return np.linalg.solve(X.T @ X + lam * np.eye(X.shape[1]), X.T @ y)


def ols(X, y):
    return np.linalg.lstsq(X, y, rcond=None)[0]


def cv_lambda(X, y, rng, k=5):
    folds = np.array_split(rng.permutation(len(y)), k)
    err = np.zeros(len(GRID))
    for f in folds:
        tr = np.setdiff1d(np.arange(len(y)), f)
        for i, lam in enumerate(GRID):
            b = ridge(X[np.r_[tr, f]], y[np.r_[tr, f]], lam); err[i] += ((X[f] @ b - y[f]) ** 2).mean()
    return GRID[int(np.argmin(err))]


def replicate(p, rng):
    beta = rng.normal(0, TAU, p)
    X = rng.normal(size=(N_TRAIN, p)); y = X @ beta + rng.normal(0, NOISE, N_TRAIN)
    Xt = rng.normal(size=(N_TEST, p)); yt = Xt @ beta + rng.normal(0, NOISE, N_TEST)
    lam = cv_lambda(X, y, rng)
    mse = lambda b: float(((Xt @ b - yt) ** 2).mean())
    return mse(ols(X, y)) - mse(ridge(X, y, lam)), float(lam)


def tint(x):
    x = np.asarray(x); m = x.mean(); se = x.std(ddof=1) / np.sqrt(len(x)); q = stats.t.ppf(1 - (1 - LEVEL) / 2, len(x) - 1)
    return [float(m), float(m - q * se), float(m + q * se)]


if __name__ == "__main__":
    mode = sys.argv[1]; tag = 0 if mode == "--main" else 1; R = REPS[mode]
    res = {"diff": {}, "lambda_median": {}}; raw = {}
    for p in P_LIST:
        out = [replicate(p, np.random.default_rng([20261203, p, r, tag])) for r in range(R)]
        raw[p] = np.array([o[0] for o in out]); res["diff"][p] = tint(raw[p]); res["lambda_median"][p] = float(np.median([o[1] for o in out]))
    a, b = raw[50], raw[10]; d = a.mean() - b.mean(); se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    q = stats.norm.ppf(1 - (1 - LEVEL) / 2); res["H2_diff"] = [float(d), float(d - q * se), float(d + q * se)]
    h1 = res["diff"][50]; h2 = res["H2_diff"]
    res["verdicts"] = {"H1": "supported" if h1[1] > 0.5 else ("not supported" if h1[2] < 0.5 else "inconclusive"),
                       "H2": "supported" if h2[1] > 0 else ("opposite" if h2[2] < 0 else "inconclusive")}
    json.dump(res, open(f"results_{mode[2:]}.json", "w"), indent=1); print(json.dumps(res, indent=1))
