"""Q2 harness: do input-attribution methods recover the known relevant bits of tiny trained networks? numpy only."""
import numpy as np

MASTER_SEED = 20261202
N_BITS, HID = 10, 32
TYPES = ["AND", "MAJ", "XOR3", "MIX"]
METHODS = ["gxi_abs", "gxi_signed", "ig_abs", "ablate0", "permute"]
X_ALL = np.array([[1 if (i >> b) & 1 else -1 for b in range(N_BITS)] for i in range(1 << N_BITS)], dtype=float)


def make_task(ftype, seed):
    rng = np.random.default_rng([MASTER_SEED, seed, TYPES.index(ftype), 11])
    k = 4 if ftype == "MIX" else 3
    rel = sorted(rng.choice(N_BITS, k, replace=False).tolist())
    X = X_ALL
    if ftype == "AND": y = np.where(X[:, rel].min(1) > 0, 1.0, -1.0)
    elif ftype == "MAJ": y = np.sign(X[:, rel].sum(1))
    elif ftype == "XOR3": y = X[:, rel].prod(1)
    else:  # MIX: if x_c = +1 then x_a * x_b else x_d (a multiplexer-like function of 4 bits)
        a, b, c, d = rel; y = np.where(X[:, c] > 0, X[:, a] * X[:, b], X[:, d])
    return rel, y


class Net:
    def __init__(self, W1, b1, w2, b2): self.W1, self.b1, self.w2, self.b2 = W1, b1, w2, b2
    def f(self, X): return np.tanh(X @ self.W1.T + self.b1) @ self.w2 + self.b2
    def grad(self, X):
        h = np.tanh(X @ self.W1.T + self.b1)
        return ((1 - h ** 2) * self.w2) @ self.W1          # d f / d x, shape (n, N_BITS)


def train(y, seed, steps=6000, lr=0.02):
    rng = np.random.default_rng([MASTER_SEED, seed, 5])
    W1 = rng.normal(0, 1 / np.sqrt(N_BITS), (HID, N_BITS)); b1 = np.zeros(HID); w2 = rng.normal(0, 1 / np.sqrt(HID), HID); b2 = 0.0
    P = [W1, b1, w2, np.array(b2)]; m = [np.zeros_like(p) for p in P]; v = [np.zeros_like(p) for p in P]
    X = X_ALL; n = len(X)
    for t in range(1, steps + 1):
        h = np.tanh(X @ P[0].T + P[1]); f = h @ P[2] + P[3]
        g = -y / (1 + np.exp(np.clip(y * f, -30, 30))) / n          # d loss / d f for logistic loss
        gh = np.outer(g, P[2]) * (1 - h ** 2)
        grads = [gh.T @ X, gh.sum(0), h.T @ g, np.array(g.sum())]
        for i in range(4):
            m[i] = 0.9 * m[i] + 0.1 * grads[i]; v[i] = 0.999 * v[i] + 0.001 * grads[i] ** 2
            P[i] = P[i] - lr * (m[i] / (1 - 0.9 ** t)) / (np.sqrt(v[i] / (1 - 0.999 ** t)) + 1e-8)
    net = Net(P[0], P[1], P[2], float(P[3]))
    acc = float((np.sign(net.f(X)) == y).mean())
    return net, acc


def attributions(net, y, seed):
    X = X_ALL; out = {}
    G = net.grad(X)
    out["gxi_abs"] = np.abs(G * X).mean(0)
    out["gxi_signed"] = np.abs((G * X).mean(0))
    ig = np.zeros_like(X); steps = 20
    for s in range(steps): ig += net.grad(X * ((s + 0.5) / steps)) * X / steps
    out["ig_abs"] = np.abs(ig).mean(0)
    f0 = net.f(X); ab = np.zeros(N_BITS)
    for i in range(N_BITS):
        Xa = X.copy(); Xa[:, i] = 0.0; ab[i] = np.abs(f0 - net.f(Xa)).mean()
    out["ablate0"] = ab
    rng = np.random.default_rng([MASTER_SEED, seed, 6]); pm = np.zeros(N_BITS); acc0 = (np.sign(f0) == y).mean()
    for i in range(N_BITS):
        d = 0.0
        for _ in range(5):
            Xp = X.copy(); Xp[:, i] = rng.permutation(Xp[:, i]); d += acc0 - (np.sign(net.f(Xp)) == y).mean()
        pm[i] = d / 5
    out["permute"] = pm
    return out


def auroc(scores, rel):
    rel = set(rel); pos = [scores[i] for i in range(N_BITS) if i in rel]; neg = [scores[i] for i in range(N_BITS) if i not in rel]
    wins = sum((p > q) + 0.5 * (p == q) for p in pos for q in neg)
    return wins / (len(pos) * len(neg))
