"""Tests for the amendment-2 fixes of Q1 (grad_is start, bisection bracket) and the Q2 symmetry premise."""
import pathlib, importlib.util, numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent / "studies/zero-cost-loop"

def _load(name, rel):
    s = importlib.util.spec_from_file_location(name, ROOT / rel); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

a2 = _load("q1_harness_a2", "q1-rare-output/amendment-2/harness_a2.py")
q2 = _load("q2_harness_t", "q2-attribution-ground-truth/harness.py")

def test_frozen_grad_is_was_stuck_and_fixed_one_moves():
    m = a2.MLPModel("D", 1000)
    assert np.linalg.norm(m.d_and_grad(np.zeros(16))[1]) == 0.0      # the bug: zero gradient at the old start
    rng = np.random.default_rng(0); X0 = rng.standard_normal((a2.N_START, 16))
    assert np.linalg.norm(m.d_and_grad(X0[0])[1]) > 0                  # a random start has a gradient

def test_fixed_grad_is_correct_on_gaussian_case_and_budget():
    mu, sig, delta = -14.0, 4.0, 2.0
    m = a2.LinearGaussModel(mu, sig); pa = a2.analytic_p(mu, sig, delta)
    errs = [abs(np.log10(a2.est_grad_is(m, delta, 1 << 14, np.random.default_rng(i)) / pa)) for i in range(10)]
    assert np.median(errs) < 0.05
    m.calls = 0; a2.est_grad_is(m, delta, 1 << 14, np.random.default_rng(0)); assert m.calls == 1 << 14

def test_bisection_reaches_targets_beyond_old_bracket():
    m = a2.LinearGaussModel(0.0, 30.0)          # needs delta well above 60 for p = 1e-5
    hist, pc = a2.ground_truth_hist(m, n_log2=22, chunks=8, seed=1)
    delta = a2.delta_for_p(hist, pc, 1e-5)
    assert delta > 60 and abs(np.log10(a2.p_from_hist(hist, pc, delta)[0]) + 5) < 0.01

def test_gxi_signed_is_zero_on_exactly_odd_net_premise_of_N3():
    rng = np.random.default_rng(0)
    net = q2.Net(rng.normal(size=(32, 10)), np.zeros(32), rng.normal(size=32), 0.0)   # no biases: exactly odd
    rel, y = q2.make_task("MAJ", 0)
    A = q2.attributions(net, y, 0)
    assert A["gxi_signed"].max() < 1e-12 * A["gxi_abs"].max()

def test_fixed_grad_is_leaves_origin_on_family_D_model():
    m = a2.MLPModel("D", 1000); seen = []
    orig = m.d_and_grad
    def rec(x):
        seen.append(x.copy()); return orig(x)
    m.d_and_grad = rec
    est = a2.est_grad_is(m, 10.0, 1 << 12, np.random.default_rng(0))
    assert np.isfinite(est) and est > 0
    assert min(np.linalg.norm(x) for x in seen) > 0.5                 # never at the stuck point
    assert np.linalg.norm(seen[-1] - seen[0]) > 0.1                    # Adam moved
