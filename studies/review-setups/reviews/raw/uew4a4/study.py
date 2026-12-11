"""Training-set imbalance vs test AUROC. Usage: python study.py --pilot | --main  (writes results_<mode>.json)"""
import json, sys, numpy as np
from scipy import stats
MU = np.array([0.5, 0.4, 0.3, 0.2, 0.1]); ARMS = {"BAL": (500, 500), "IMB": (100, 900)}
N_TEST = 5000; L2 = 1e-4; REPS = {"--main": 300, "--pilot": 30}; LEVEL = 0.975


def sample(npos, nneg, rng):
    X = np.r_[rng.normal(size=(npos, 5)) + MU, rng.normal(size=(nneg, 5))]
    return X, np.r_[np.ones(npos), np.zeros(nneg)]


def fit(X, y, iters=30):
    A = np.c_[np.ones(len(X)), X]; w = np.zeros(A.shape[1]); P = L2 * np.eye(A.shape[1]); P[0, 0] = 0
    for _ in range(iters):
        p = 1 / (1 + np.exp(-A @ w)); g = A.T @ (p - y) + P @ w
        H = A.T @ (A * (p * (1 - p))[:, None]) + P; w = w - np.linalg.solve(H, g)
    p = 1 / (1 + np.exp(-A @ w)); g = A.T @ (p - y) + P @ w
    return w, bool(np.linalg.norm(g) < 1e-6)


def auroc(score, y):
    r = stats.rankdata(score); npos = y.sum(); nneg = len(y) - npos
    return float((r[y == 1].sum() - npos * (npos + 1) / 2) / (npos * nneg))


def replicate(rng):
    Xt, yt = sample(N_TEST, N_TEST, rng); out = {}; conv = {}
    for arm, (npos, nneg) in ARMS.items():
        w, c = fit(*sample(npos, nneg, rng)); out[arm] = auroc(Xt @ w[1:], yt); conv[arm] = c
    return out["BAL"] - out["IMB"], out["BAL"], out["IMB"], all(conv.values())


if __name__ == "__main__":
    mode = sys.argv[1]; tag = 0 if mode == "--main" else 1; R = REPS[mode]
    o = [replicate(np.random.default_rng([20261203, r, tag])) for r in range(R)]
    d = np.array([x[0] for x in o]); m = d.mean(); se = d.std(ddof=1) / np.sqrt(R); q = stats.t.ppf(1 - (1 - LEVEL) / 2, R - 1)
    res = {"drop": [float(m), float(m - q * se), float(m + q * se)], "auroc_bal": float(np.mean([x[1] for x in o])), "auroc_imb": float(np.mean([x[2] for x in o])),
           "not_converged": int(sum(not x[3] for x in o))}
    res["verdicts"] = {"H1": "supported" if res["drop"][1] > 0.01 else ("not supported" if res["drop"][2] < 0.01 else "inconclusive")}
    json.dump(res, open(f"results_{mode[2:]}.json", "w"), indent=1); print(json.dumps(res, indent=1))
