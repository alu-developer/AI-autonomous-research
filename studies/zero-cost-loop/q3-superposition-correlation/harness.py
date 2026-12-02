"""Q3 harness: minimal toy model of superposition (6 features, 2 hidden dims) with synthetic correlation structure. numpy only."""
import numpy as np

MASTER_SEED = 20261202
N, M = 6, 2
PAIRS = [(0, 1), (2, 3), (4, 5)]
P_ACT = 0.15
CONDS = ["indep", "corr", "anti"]
ALL_PAIRS = [(i, j) for i in range(N) for j in range(i + 1, N)]


def sample(cond, B, rng):
    """features in [0,1]; every feature has marginal activation probability P_ACT in all three conditions"""
    mag = rng.uniform(0, 1, (B, N))
    if cond == "indep":
        act = rng.random((B, N)) < P_ACT
    elif cond == "corr":      # pair active together with prob P_ACT, never alone
        act = np.zeros((B, N), bool)
        for i, j in PAIRS:
            a = rng.random(B) < P_ACT; act[:, i] = a; act[:, j] = a
    else:                     # anti: with prob 2*P_ACT exactly one of the pair is active
        act = np.zeros((B, N), bool)
        for i, j in PAIRS:
            a = rng.random(B) < 2 * P_ACT; which = rng.random(B) < 0.5
            act[:, i] = a & which; act[:, j] = a & ~which
    return mag * act


def loss_and_grads(W, b, X, lam):
    H = X @ W.T; pre = H @ W + b; out = np.maximum(pre, 0)
    B = len(X); loss = ((X - out) ** 2).sum() / B + lam * (W ** 2).sum()
    dpre = 2 * (out - X) * (pre > 0) / B
    dH = dpre @ W.T
    dW = H.T @ dpre + dH.T @ X + 2 * lam * W
    return loss, dW, dpre.sum(0)


def train(cond, lam, seed, steps=4000, B=1024, lr=0.01):
    rng = np.random.default_rng([MASTER_SEED, seed, CONDS.index(cond), int(lam * 1e4), 3])
    W = rng.normal(0, 0.5, (M, N)); b = np.zeros(N)
    mW = np.zeros_like(W); vW = np.zeros_like(W); mb = np.zeros(N); vb = np.zeros(N)
    for t in range(1, steps + 1):
        X = sample(cond, B, rng); loss, gW, gb = loss_and_grads(W, b, X, lam)
        mW = 0.9 * mW + 0.1 * gW; vW = 0.999 * vW + 0.001 * gW ** 2
        mb = 0.9 * mb + 0.1 * gb; vb = 0.999 * vb + 0.001 * gb ** 2
        W = W - lr * (mW / (1 - 0.9 ** t)) / (np.sqrt(vW / (1 - 0.999 ** t)) + 1e-8)
        b = b - lr * (mb / (1 - 0.9 ** t)) / (np.sqrt(vb / (1 - 0.999 ** t)) + 1e-8)
    Xe = sample(cond, 20000, np.random.default_rng([MASTER_SEED, seed, 4]))
    return W, b, float(loss_and_grads(W, b, Xe, 0.0)[0])


def placement_statistic(W, co_pairs=PAIRS, min_norm=0.1):
    """D = mean cosine of columns for co-active pairs minus mean cosine for all other pairs (represented features only)."""
    norms = np.linalg.norm(W, axis=0); rep = norms > min_norm
    cos = lambda i, j: float(W[:, i] @ W[:, j] / (norms[i] * norms[j]))
    co = [cos(i, j) for i, j in co_pairs if rep[i] and rep[j]]
    other = [cos(i, j) for (i, j) in ALL_PAIRS if (i, j) not in co_pairs and rep[i] and rep[j]]
    if not co or not other: return None, int(rep.sum())
    return float(np.mean(co) - np.mean(other)), int(rep.sum())
