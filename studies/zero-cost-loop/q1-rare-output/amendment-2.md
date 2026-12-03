# Q1 Amendment 2 (2026-12-03): recomputation after the blind design review (written before any recomputed number exists)

Requested by the author ("recompute q1 and q2"). Status: machine-produced, not human-reviewed. The original results and verdicts stay in `results.md` and `results/analysis.json`; the recomputation is reported next to them, never in place of them.

## What the retro design review found (`../design-review-test/results.md`)
- N1: `est_grad_is` starts Adam at x = 0. The networks have no biases, so in family D (ReLU) every pre-activation is 0 there, the gradient is exactly 0 and Adam never moves: grad_is was naive sampling in D.
- N2: `delta_for_p` stops silently at its bracket [-60, 60]: 59 of 144 D targets and 18 of 144 L targets sit at the bracket (3 and 8 of them are rare targets). Their recorded `p` is still the correct brute-force value at the recorded delta; they are just not the drawn p*.
- N4: `analysis.py` uses 2.5% tails (95% intervals), while the spec says 97.5%.
- P1: family L's logit difference d is not Gaussian, so H3 does not test "Gaussian vs non-Gaussian".

## Changes (fixed now)
1. **grad_is start point (fixes N1).** New function `est_grad_is_v2` in `rerun_grad_is.py`: draw 64 points from N(0, I), start Adam at the one with the highest log sigmoid(d - delta) - |x|^2/2, then the frozen 100 Adam steps (lr 0.1) and the frozen proposal N(x*, I). The 64 draws and 100 steps count against the budget, so 2^14 - 164 samples remain. Nothing else in the estimator changes. Seeds: `[MASTER_SEED, seed, j, 3, r, 2]` (new stream; the other estimators' stored values are reused unchanged).
2. **Targets (N2).** The stored targets (delta, p, se) are reused unchanged. Primary analysis: all targets as before. Sensitivity: the same analysis without the bracket-clipped targets (|delta| = 60).
3. **Intervals (N4).** 97.5% two-sided as the spec says: quantiles 0.0125 and 0.9875 (`analysis_v2.py`). Bootstrap and seed unchanged (10,000, 20261202).
4. **Verdict rules H1 and H2 unchanged.** H3 is still computed by its frozen rule but reported as "not a test of Gaussianity (premise P1 false)"; it compares a near-linear and a ReLU family only.
5. A test is added (`tests/test_q1_rare_output.py::test_grad_is_v2_moves_in_family_D`): on a family-D model with pilot seed 1000, the v2 start point and the Adam end point are away from 0 and the gradient is nonzero.

## Forecasts for the recomputed numbers (before running; 80% intervals)
- grad_is v2 mean score on rare targets, family D: [0.1, 1.2]; family L: [0.01, 0.3].
- H1 (all three comparisons in D): supported 0.15 (ce_is vs naive is unchanged and was strongly negative, so H1 should stay "not supported").
- grad_is v2 beats naive in D (lower bound of naive - grad_is above 0): 0.6.

## Design review of this amendment
Required by `docs/design-review.md` before the rerun: `design-review-amendment-2.md`.
