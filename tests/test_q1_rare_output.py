import sys, pathlib, numpy as np
import importlib.util
_spec = importlib.util.spec_from_file_location("q1_harness", pathlib.Path(__file__).resolve().parent.parent / "studies/zero-cost-loop/q1-rare-output/harness.py")
h = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(h)

MU, SIG = -14.0, 4.0

def test_ground_truth_matches_analytic():
    m = h.LinearGaussModel(MU, SIG)
    hist, pc = h.ground_truth_hist(m, n_log2=22, chunks=8, seed=3)
    for delta in (-2.0, 1.0):
        p, se = h.p_from_hist(hist, pc, delta); pa = h.analytic_p(MU, SIG, delta)
        assert abs(p / pa - 1) < 0.03, (delta, p, pa)

def _median_logerr(fn, delta, **kw):
    m = h.LinearGaussModel(MU, SIG); pa = h.analytic_p(MU, SIG, delta)
    errs = [abs(np.log10(max(fn(m, delta, 1 << 14, np.random.default_rng(i), **kw), 1e-12) / pa)) for i in range(15)]
    return float(np.median(errs)), pa

def test_estimators_correct_on_moderate_case():
    delta = -4.0   # p about 1e-3-1e-2
    for name, fn in h.ESTIMATORS.items():
        e, pa = _median_logerr(fn, delta)
        assert e < 0.12, (name, e, pa)   # within about 30 percent

def test_planted_bug_is_caught():
    # CE importance sampling without the likelihood-ratio weights is a deliberate bug; the check must flag it
    e, pa = _median_logerr(h.est_ce_is, 0.0, weighted=False)
    assert e > 0.3, e

def test_ground_truth_handles_wide_tails():
    # added after the clipping bug: Gaussian d with sd 30 and mean -70 reaches values above 40 (the old histogram range)
    m = h.LinearGaussModel(-70.0, 30.0)
    hist, pc = h.ground_truth_hist(m, n_log2=22, chunks=8, seed=4)
    for delta in (30.0, 45.0):
        p, se = h.p_from_hist(hist, pc, delta); pa = h.analytic_p(-70.0, 30.0, delta)
        assert abs(p / pa - 1) < 0.1, (delta, p, pa)


def test_grad_is_v2_moves_in_family_D():
    """Amendment 2: the fixed gradient IS must leave x = 0 in family D (the frozen version did not)."""
    import importlib.util, pathlib, numpy as np
    p = pathlib.Path(__file__).resolve().parent.parent / "studies/zero-cost-loop/q1-rare-output"
    import sys; sys.path.insert(0, str(p))
    s = importlib.util.spec_from_file_location("q1_rerun", p / "rerun_grad_is.py"); mod = importlib.util.module_from_spec(s); s.loader.exec_module(mod)
    m = mod.h.MLPModel("D", 1000)
    d0, g0 = m.d_and_grad(np.zeros(mod.h.DIM)); assert np.linalg.norm(g0) == 0.0   # the bug: zero gradient at 0
    v, xs, xe = mod.est_grad_is_v2(m, 5.0, 1 << 12, np.random.default_rng(1))
    assert np.linalg.norm(xs) > 0.5 and np.linalg.norm(xe) > 0.5
    assert np.linalg.norm(xe - xs) > 0.5          # Adam actually moved (fails with steps=0)
    obj = lambda x: float(mod.h.log_sigmoid(m.d(x[None])[0] - 5.0) - 0.5 * x @ x)
    assert obj(xe) > obj(xs)                       # and improved the objective
    # v2 is also correct on the analytic Gaussian case
    e, pa = _median_logerr(lambda mm, d, B, rng: mod.est_grad_is_v2(mm, d, B, rng)[0], -4.0)
    assert e < 0.12, e
