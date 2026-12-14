"""Q2 rerun harness (harder material, demanded by the go/no-go gate). Same functions, network, optimiser and five
attribution methods as the frozen original (`../../zero-cost-loop/q2-attribution-ground-truth/harness.py`, imported
unchanged). Two changes, both from the original study's own 'proposed next step':
  * biased inputs: each bit is +1 with probability P_PLUS (0.5 in the original), independently;
  * the net is trained on M_TRAIN inputs drawn from that distribution (the original trained on all 1024 inputs),
    and attributions are computed on a fresh evaluation sample of N_EVAL inputs from the same distribution.
The relevant bits are still known by construction (the function's support). Exclusion: training accuracy < 1.0."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
_spec = importlib.util.spec_from_file_location(
    "q2_original_harness", os.path.join(HERE, "..", "..", "zero-cost-loop", "q2-attribution-ground-truth", "harness.py"))
h0 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(h0)  # frozen original: Net, auroc, constants
# loaded by file path, not via sys.path: the original folder has a run_main.py that runs its whole study on import

N_BITS, HID, TYPES, METHODS = h0.N_BITS, h0.HID, h0.TYPES, h0.METHODS
MASTER_SEED = 20261214
N_EVAL = 1024


def target(ftype, rel, X):
    if ftype == "AND": return np.where(X[:, rel].min(1) > 0, 1.0, -1.0)
    if ftype == "MAJ": return np.sign(X[:, rel].sum(1))
    if ftype == "XOR3": return X[:, rel].prod(1)
    a, b, c, d = rel
    return np.where(X[:, c] > 0, X[:, a] * X[:, b], X[:, d])


def make_task(ftype, seed, p_plus, m_train):
    rng = np.random.default_rng([MASTER_SEED, seed, TYPES.index(ftype), 11])
    k = 4 if ftype == "MIX" else 3
    rel = sorted(rng.choice(N_BITS, k, replace=False).tolist())
    Xtr = np.where(rng.random((m_train, N_BITS)) < p_plus, 1.0, -1.0)
    Xev = np.where(rng.random((N_EVAL, N_BITS)) < p_plus, 1.0, -1.0)
    return rel, Xtr, target(ftype, rel, Xtr), Xev, target(ftype, rel, Xev)


def train(X, y, seed, steps=6000, lr=0.02):
    """Same optimiser and initialisation as the original `harness.train`, on a given training set."""
    rng = np.random.default_rng([MASTER_SEED, seed, 5])
    W1 = rng.normal(0, 1 / np.sqrt(N_BITS), (HID, N_BITS)); b1 = np.zeros(HID); w2 = rng.normal(0, 1 / np.sqrt(HID), HID)
    P = [W1, b1, w2, np.array(0.0)]; m = [np.zeros_like(p) for p in P]; v = [np.zeros_like(p) for p in P]
    n = len(X)
    for t in range(1, steps + 1):
        hh = np.tanh(X @ P[0].T + P[1]); f = hh @ P[2] + P[3]
        g = -y / (1 + np.exp(np.clip(y * f, -30, 30))) / n
        gh = np.outer(g, P[2]) * (1 - hh ** 2)
        grads = [gh.T @ X, gh.sum(0), hh.T @ g, np.array(g.sum())]
        for i in range(4):
            m[i] = 0.9 * m[i] + 0.1 * grads[i]; v[i] = 0.999 * v[i] + 0.001 * grads[i] ** 2
            P[i] = P[i] - lr * (m[i] / (1 - 0.9 ** t)) / (np.sqrt(v[i] / (1 - 0.999 ** t)) + 1e-8)
    net = h0.Net(P[0], P[1], P[2], float(P[3]))
    return net, float((np.sign(net.f(X)) == y).mean())


def attributions(net, X, y, seed):
    """The original five methods, computed on the evaluation sample X instead of the full cube."""
    out = {}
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


CUBE_ACC_MIN = 0.99  # v2 (design review round 1, problem 1): the target's support is the ground truth only if the net computes the target


def cube_accuracy(net, ftype, rel, p_plus):
    """Exact accuracy of the net against the target over all 1,024 inputs, weighted by the input distribution."""
    X = h0.X_ALL
    w = np.prod(np.where(X > 0, p_plus, 1 - p_plus), 1)
    return float((w * (np.sign(net.f(X)) == target(ftype, rel, X))).sum())


def one_model(ftype, seed, p_plus, m_train):
    rel, Xtr, ytr, Xev, yev = make_task(ftype, seed, p_plus, m_train)
    net, acc = train(Xtr, ytr, seed)
    rec = {"type": ftype, "seed": seed, "p_plus": p_plus, "m_train": m_train, "rel": rel, "train_acc": acc,
           "eval_acc": float((np.sign(net.f(Xev)) == yev).mean()), "cube_acc": cube_accuracy(net, ftype, rel, p_plus),
           "excluded": bool(acc < 1.0)}
    if not rec["excluded"]:
        A = attributions(net, Xev, yev, seed)
        rec["auroc"] = {m: h0.auroc(A[m], rel) for m in METHODS}
        rec["top_k_exact"] = {m: bool(set(sorted(range(N_BITS), key=lambda i: -A[m][i])[:len(rel)]) == set(rel)) for m in METHODS}
        rec["scores"] = {m: [float(x) for x in A[m]] for m in METHODS}
    return rec
