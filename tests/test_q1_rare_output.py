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
