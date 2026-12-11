"""Q1 harness: estimating the average probability of a rare output class in small classifiers.
Only numpy. Spec: spec.md (frozen before the main run). Nothing here calls the network or any API."""
import numpy as np

MASTER_SEED = 20261202
DIM, H, K = 16, 32, 20          # input dim, hidden width, classes
LEAK = {"D": 0.0, "L": 0.95}    # family D: ReLU; family L: leaky ReLU slope 0.95 (near-linear)
GAIN = {"D": 30.0, "L": 8.0}    # output-layer gain, chosen in the design pilot (pilot_design.py) so naive sampling is equally hard in both families
FLOOR = 1e-12
GH_N = 80


def sigmoid(x):
    return 0.5 * (1.0 + np.tanh(0.5 * x))


def log_sigmoid(x):
    return -np.logaddexp(0.0, -x)


class MLPModel:
    """z = W3 act(W2 act(W1 x)); target class 0; d = z0 - logsumexp(z[1:]); p0 = sigmoid(d - delta)."""
    def __init__(self, family, seed):
        rng = np.random.default_rng([MASTER_SEED, seed, 1 if family == "D" else 2])
        self.leak = LEAK[family]
        self.W1 = rng.normal(0, np.sqrt(2 / DIM), (H, DIM))
        self.W2 = rng.normal(0, np.sqrt(2 / H), (H, H))
        self.W3 = rng.normal(0, np.sqrt(2 / H), (K, H)) * GAIN[family]
        self.calls = 0

    def _act(self, u):
        return np.where(u > 0, u, self.leak * u)

    def d(self, X):
        self.calls += len(X)
        if X.dtype == np.float32:
            if not hasattr(self, "_f32"):
                self._f32 = tuple(w.astype(np.float32) for w in (self.W1, self.W2, self.W3))
            W1, W2, W3 = self._f32
            a1 = self._act(X @ W1.T); a2 = self._act(a1 @ W2.T); z = a2 @ W3.T
            zr = z[:, 1:]; m = zr.max(1)
            logS = m + np.log(np.exp(zr - m[:, None]).sum(1))
            return (z[:, 0] - logS).astype(np.float64)
        a1 = self._act(X @ self.W1.T)
        a2 = self._act(a1 @ self.W2.T)
        z = a2 @ self.W3.T
        zr = z[:, 1:]
        m = zr.max(1)
        logS = m + np.log(np.exp(zr - m[:, None]).sum(1))
        return z[:, 0] - logS

    def d_and_grad(self, x):
        """d and grad_x d for a single x (counts as one call)."""
        self.calls += 1
        u1 = self.W1 @ x; a1 = self._act(u1)
        u2 = self.W2 @ a1; a2 = self._act(u2)
        z = self.W3 @ a2
        zr = z[1:]
        e = np.exp(zr - zr.max()); sm = e / e.sum()
        d = z[0] - (zr.max() + np.log(e.sum()))
        gz = np.zeros(K); gz[0] = 1.0; gz[1:] = -sm
        g2 = (self.W3.T @ gz) * np.where(u2 > 0, 1.0, self.leak)
        g1 = (self.W2.T @ g2) * np.where(u1 > 0, 1.0, self.leak)
        return d, self.W1.T @ g1


class LinearGaussModel:
    """Test model: d(x) = mu + w.x exactly Gaussian, N(mu, |w|^2). Used to check the code against an analytic answer."""
    def __init__(self, mu, sigma, dim=DIM, seed=0):
        w = np.random.default_rng(seed).normal(size=dim); self.w = sigma * w / np.linalg.norm(w)
        self.mu = mu; self.calls = 0
    def d(self, X):
        self.calls += len(X); return self.mu + X @ self.w
    def d_and_grad(self, x):
        self.calls += 1; return self.mu + x @ self.w, self.w.copy()


def analytic_p(mu, sigma, delta):
    t = np.linspace(-12.0, 12.0, 240001)
    pdf = np.exp(-0.5 * t ** 2) / np.sqrt(2 * np.pi)
    return float(np.sum(pdf * sigmoid(mu + sigma * t - delta)) * (t[1] - t[0]))


# ---------------- ground truth by brute force (histogram of d) ----------------
BIN_LO, BIN_HI, NBIN = -400.0, 400.0, 40000   # width 0.02; range widened after the 2026-12-02 clipping bug (see deviations.md)

def ground_truth_hist(model, n_log2=27, chunks=8, batch=1 << 19, seed=0):
    rng = np.random.default_rng([MASTER_SEED, seed, 99])
    n_total = 1 << n_log2; per_chunk = n_total // chunks
    hist = np.zeros((chunks, NBIN)); under = 0
    for c in range(chunks):
        done = 0
        while done < per_chunk:
            b = min(batch, per_chunk - done)
            X = rng.standard_normal((b, DIM)).astype(np.float32)
            dd = model.d(X.astype(np.float64)) if isinstance(model, LinearGaussModel) else model.d(X)
            idx = np.clip(((dd - BIN_LO) / (BIN_HI - BIN_LO) * NBIN).astype(np.int64), 0, NBIN - 1)
            if dd.max() >= BIN_HI: raise ValueError(f'd above histogram range: {dd.max()}')   # guard added after the clipping bug
            hist[c] += np.bincount(idx, minlength=NBIN); done += b
    return hist, per_chunk


def p_from_hist(hist, per_chunk, delta):
    centers = BIN_LO + (np.arange(NBIN) + 0.5) * (BIN_HI - BIN_LO) / NBIN
    s = sigmoid(centers - delta)
    per = hist @ s / per_chunk          # per-chunk estimates
    return float(per.mean()), float(per.std(ddof=1) / np.sqrt(len(per)))


def delta_for_p(hist, per_chunk, p_target):
    lo, hi = -60.0, 60.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if p_from_hist(hist, per_chunk, mid)[0] > p_target: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)


# ---------------- estimators (each uses a budget of B model calls) ----------------
def est_naive(model, delta, B, rng):
    d = model.d(rng.standard_normal((B, DIM)))
    return float(sigmoid(d - delta).mean())


def est_gld(model, delta, B, rng):
    d = model.d(rng.standard_normal((B, DIM)))
    mu, sd = d.mean(), d.std(ddof=1)
    t, w = np.polynomial.hermite_e.hermegauss(GH_N)
    return float((w * sigmoid(mu + sd * t - delta)).sum() / np.sqrt(2 * np.pi))


def est_ce_is(model, delta, B, rng, rounds=4, smooth=0.7, weighted=True):
    m = np.zeros(DIM); s = np.ones(DIM); n = B // rounds; est = 0.0
    for r in range(rounds):
        X = m + s * rng.standard_normal((n, DIM))
        logw = -0.5 * (X ** 2).sum(1) + 0.5 * (((X - m) / s) ** 2).sum(1) + np.log(s).sum()
        w = np.exp(logw) if weighted else np.ones(n)     # weighted=False is the planted bug used in tests
        f = sigmoid(model.d(X) - delta)
        v = f * w; est = float(v.mean())
        if v.sum() > 0 and r < rounds - 1:
            om = v / v.sum(); m_new = om @ X
            s_new = np.sqrt(om @ (X - m_new) ** 2 + 1e-3)
            m = smooth * m_new + (1 - smooth) * m; s = smooth * s_new + (1 - smooth) * s
    return est


def est_grad_is(model, delta, B, rng, steps=100, lr=0.1):
    x = np.zeros(DIM); mom = np.zeros(DIM); vel = np.zeros(DIM)    # Adam on log f(x) - |x|^2/2
    for t in range(1, steps + 1):
        d, g = model.d_and_grad(x)
        grad = sigmoid(-(d - delta)) * g - x
        mom = 0.9 * mom + 0.1 * grad; vel = 0.999 * vel + 0.001 * grad ** 2
        x = x + lr * (mom / (1 - 0.9 ** t)) / (np.sqrt(vel / (1 - 0.999 ** t)) + 1e-8)
    n = B - steps
    X = x + rng.standard_normal((n, DIM))
    logw = -0.5 * (X ** 2).sum(1) + 0.5 * ((X - x) ** 2).sum(1)
    return float((sigmoid(model.d(X) - delta) * np.exp(logw)).mean())


ESTIMATORS = {"naive": est_naive, "gld": est_gld, "ce_is": est_ce_is, "grad_is": est_grad_is}
