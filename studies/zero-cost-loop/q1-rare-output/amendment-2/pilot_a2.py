"""Amendment-2 pilot on NON-main seeds 1000-1001 (main seeds are 0-23): mechanics only. Does grad_is leave x = 0, does the new
bisection reach the targets, how long does ground truth take. Output: pilot_a2.txt. Not used for any result."""
import time, numpy as np, harness_a2 as h
for fam in "DL":
    for seed in (1000, 1001):
        m = h.MLPModel(fam, seed); t0 = time.time()
        hist, pc = h.ground_truth_hist(m, n_log2=22, chunks=8, seed=seed); tg = time.time() - t0
        for lp in (-5.3, -3.5):
            delta = h.delta_for_p(hist, pc, 10 ** lp); p = h.p_from_hist(hist, pc, delta)[0]
            # instrument the start and end point of grad_is (same code path, copied objective)
            rng = np.random.default_rng(1)
            X0 = rng.standard_normal((h.N_START, h.DIM)); obj = h.log_sigmoid(m.d(X0) - delta) - 0.5 * (X0 ** 2).sum(1)
            est = h.est_grad_is(m, delta, 1 << 14, np.random.default_rng(1))
            print(f"{fam} seed {seed} gt {tg:.1f}s target 1e{lp}: delta {delta:.2f} p {p:.2e} (hit {abs(np.log10(p) - lp) < 0.01}); "
                  f"start |x0| {np.linalg.norm(X0[np.argmax(obj)]):.2f}, grad norm at x0 {np.linalg.norm(m.d_and_grad(X0[np.argmax(obj)])[1]):.1f}; grad_is est {est:.2e}", flush=True)
