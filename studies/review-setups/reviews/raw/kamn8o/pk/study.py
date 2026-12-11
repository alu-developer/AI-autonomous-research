"""15-NN vs 1-NN on two-moons. Usage: python study.py --pilot | --main  (writes results_<mode>.json)"""
import json, sys, numpy as np
from scipy import stats
NOISE = 0.3; N_TRAIN, N_TEST = 200, 2000; REPS = {"--main": 100, "--pilot": 20}; LEVEL = 0.975


def moons(n, rng):
    y = np.arange(n) % 2; t = rng.uniform(0, np.pi, n)
    X = np.where(y[:, None] == 0, np.c_[np.cos(t), np.sin(t)], np.c_[1 - np.cos(t), 0.5 - np.sin(t)])
    return X + rng.normal(0, NOISE, X.shape), y


def knn_acc(Xtr, ytr, Xte, yte, k):
    d = ((Xte[:, None, :] - Xtr[None, :, :]) ** 2).sum(-1)
    nn = np.argsort(d, axis=1)[:, :k]
    pred = (ytr[nn].mean(1) > 0.5).astype(int)
    return float((pred == yte).mean())


def replicate(rng):
    Xtr, ytr = moons(N_TRAIN, rng); Xte, yte = moons(N_TEST, rng)
    a1 = knn_acc(Xtr, ytr, Xte, yte, 1); a15 = knn_acc(Xtr, ytr, Xte, yte, 15)
    return a15 - a1, a1, a15


if __name__ == "__main__":
    mode = sys.argv[1]; tag = 0 if mode == "--main" else 1; R = REPS[mode]
    out = np.array([replicate(np.random.default_rng([20261203, r, tag])) for r in range(R)])
    d = out[:, 0]; m = d.mean(); se = d.std(ddof=1) / np.sqrt(R); q = stats.t.ppf(1 - (1 - LEVEL) / 2, R - 1)
    res = {"diff": [float(m), float(m - q * se), float(m + q * se)], "acc_1nn": float(out[:, 1].mean()), "acc_15nn": float(out[:, 2].mean())}
    res["verdicts"] = {"H1": "supported" if res["diff"][1] > 0.02 else ("not supported" if res["diff"][2] < 0.02 else "inconclusive")}
    json.dump(res, open(f"results_{mode[2:]}.json", "w"), indent=1); print(json.dumps(res, indent=1))
