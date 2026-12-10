import pathlib, importlib.util, numpy as np
_spec = importlib.util.spec_from_file_location("q3_harness", pathlib.Path(__file__).resolve().parent.parent / "studies/zero-cost-loop/q3-superposition-correlation/harness.py")
h = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(h)

def test_gradients_match_finite_differences():
    rng = np.random.default_rng(0); W = rng.normal(0, 0.5, (h.M, h.N)); b = rng.normal(0, 0.1, h.N); X = h.sample("corr", 64, rng)
    L, dW, db = h.loss_and_grads(W, b, X, 0.01)
    for (i, j) in [(0, 0), (1, 3), (0, 5)]:
        E = np.zeros_like(W); E[i, j] = 1e-6
        num = (h.loss_and_grads(W + E, b, X, 0.01)[0] - h.loss_and_grads(W - E, b, X, 0.01)[0]) / 2e-6
        assert abs(num - dW[i, j]) < 1e-5 * max(1, abs(num)), (i, j, num, dW[i, j])
    e = np.zeros(h.N); e[2] = 1e-6
    assert abs((h.loss_and_grads(W, b + e, X, 0.01)[0] - h.loss_and_grads(W, b - e, X, 0.01)[0]) / 2e-6 - db[2]) < 1e-5

def test_generator_has_equal_marginals_and_intended_coactivation():
    rng = np.random.default_rng(1)
    for cond, both in (("indep", 0.15 ** 2), ("corr", 0.15), ("anti", 0.0)):
        X = h.sample(cond, 200000, rng) > 0
        assert np.allclose(X.mean(0), 0.15, atol=0.006), (cond, X.mean(0))
        assert abs((X[:, 0] & X[:, 1]).mean() - both) < 0.004, cond

def test_statistic_sign_and_planted_label_bug():
    ang = np.array([0, 0.2, 2.1, 2.3, 4.2, 4.4])          # co-active pairs placed close together
    W = np.vstack([np.cos(ang), np.sin(ang)])
    D, n = h.placement_statistic(W); assert D > 0.5 and n == 6
    bad, _ = h.placement_statistic(W, co_pairs=[(0, 2), (1, 4), (3, 5)])   # wrong pairing (planted bug) must not look constructive
    assert bad < D - 0.5
