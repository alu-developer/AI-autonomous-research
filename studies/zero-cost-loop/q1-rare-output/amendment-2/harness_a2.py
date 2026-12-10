"""Q1 amendment 2 (2026-12-03): the frozen harness with two bug fixes from the blind design review (N1, N2).
Everything not redefined here is imported unchanged from ../harness.py. Spec: ./amendment.md."""
import importlib.util, pathlib
import numpy as np
_spec = importlib.util.spec_from_file_location("q1_harness_frozen", pathlib.Path(__file__).resolve().parent.parent / "harness.py")
_frozen = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_frozen)   # frozen code, unchanged
globals().update({k: v for k, v in vars(_frozen).items() if not k.startswith("__")})

N_START = 64                      # fix N1: start-point candidates, counted against the budget


def delta_for_p(hist, per_chunk, p_target):
    """Fix N2: bracket = the histogram range [-400, 400] instead of [-60, 60]; raises if the target is still outside."""
    lo, hi = BIN_LO, BIN_HI
    if not (p_from_hist(hist, per_chunk, lo)[0] > p_target > p_from_hist(hist, per_chunk, hi)[0]):
        raise ValueError("target outside bisection bracket")
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if p_from_hist(hist, per_chunk, mid)[0] > p_target: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)


def est_grad_is(model, delta, B, rng, steps=100, lr=0.1, n_start=N_START):
    """Fix N1: x = 0 is a stationary point of every bias-free ReLU net (gradient exactly 0), so Adam never moved in family D.
    Start instead at the best of n_start draws from N(0, I) by the same objective log f(x) - |x|^2/2. The draws count against B.
    Adam settings, steps, proposal N(x*, I) and the estimator are unchanged."""
    X0 = rng.standard_normal((n_start, DIM))
    obj = log_sigmoid(model.d(X0) - delta) - 0.5 * (X0 ** 2).sum(1)
    x = X0[int(np.argmax(obj))].copy(); mom = np.zeros(DIM); vel = np.zeros(DIM)
    for t in range(1, steps + 1):
        d, g = model.d_and_grad(x)
        grad = sigmoid(-(d - delta)) * g - x
        mom = 0.9 * mom + 0.1 * grad; vel = 0.999 * vel + 0.001 * grad ** 2
        x = x + lr * (mom / (1 - 0.9 ** t)) / (np.sqrt(vel / (1 - 0.999 ** t)) + 1e-8)
    n = B - steps - n_start
    X = x + rng.standard_normal((n, DIM))
    logw = -0.5 * (X ** 2).sum(1) + 0.5 * ((X - x) ** 2).sum(1)
    return float((sigmoid(model.d(X) - delta) * np.exp(logw)).mean())


ESTIMATORS = {"naive": _frozen.est_naive, "gld": _frozen.est_gld, "ce_is": _frozen.est_ce_is, "grad_is": est_grad_is}
