> **Note (2026-12-11):** this is an independent cross-check, written in a parallel thread at the same time as the canonical recomputation in `amendment-2/`. Cite `amendment-2/results.md`, not this file. The cross-check reproduces the canonical numbers exactly: `../independent-recompute-check.md`.

# Q1 Amendment 2 (2026-12-03): recomputation after the blind design review (written before any recomputed number exists)

Requested by the author ("recompute q1 and q2"). Status: machine-produced, not human-reviewed. The original results and verdicts stay in `results.md` and `results/analysis.json`; the recomputation is reported next to them, never in place of them.

## What the retro design review found (`../design-review-test/results.md`)
- N1: `est_grad_is` starts Adam at x = 0. The networks have no biases, so in family D (ReLU) every pre-activation is 0 there, the gradient is exactly 0 and Adam never moves: grad_is was naive sampling in D.
- N2: `delta_for_p` stops silently at its bracket [-60, 60]: 59 of 144 D targets and 18 of 144 L targets sit at the bracket (3 and 8 of them are rare targets). Their recorded `p` is still the correct brute-force value at the recorded delta; they are just not the drawn p*.
- N4: `analysis.py` uses 2.5% tails (95% intervals), while the spec says 97.5%.
- P1: family L's logit difference d is not Gaussian, so H3 does not test "Gaussian vs non-Gaussian".

## Changes (fixed now)
1. **grad_is start point (fixes N1).** New function `est_grad_is_v2` in `rerun_grad_is.py`: draw 64 points from N(0, I), start Adam at the one with the highest log sigmoid(d - delta) - |x|^2/2, then the frozen 100 Adam steps (lr 0.1) and the frozen proposal N(x*, I). The 64 draws and 100 steps count against the budget, so 2^14 - 164 samples remain. Nothing else in the estimator changes. Seeds: `[MASTER_SEED, seed, j, 3, r, 2]` (new stream). [Revised: the other estimators are rerun too, see revision 1 below.]
2. **[WITHDRAWN, see revision 1 below]** **Targets (N2).** The stored targets (delta, p, se) are reused unchanged. Primary analysis: all targets as before. Sensitivity: the same analysis without the bracket-clipped targets (|delta| = 60).
3. **Intervals (N4).** 97.5% two-sided as the spec says: quantiles 0.0125 and 0.9875 (`analysis_v2.py`). Bootstrap and seed unchanged (10,000, 20261202).
4. **Verdict rules H1 and H2 unchanged.** H3 is still computed by its frozen rule but reported as "not a test of Gaussianity (premise P1 false)"; it compares a near-linear and a ReLU family only.
5. A test is added (`tests/test_q1_rare_output.py::test_grad_is_v2_moves_in_family_D`): on a family-D model with pilot seed 1000, the v2 start point and the Adam end point are away from 0 and the gradient is nonzero.

## Forecasts for the recomputed numbers (before running; 80% intervals) [NOT SCORED, see revision 8 below; the H1 forecast is withdrawn, revision 2]
- grad_is v2 mean score on rare targets, family D: [0.1, 1.2]; family L: [0.01, 0.3].
- H1 (all three comparisons in D): supported 0.15 (ce_is vs naive is unchanged and was strongly negative, so H1 should stay "not supported").
- grad_is v2 beats naive in D (lower bound of naive - grad_is above 0): 0.6.

## Design review of this amendment
Required by `docs/design-review.md` before the rerun: `crosscheck-design-review.md`.

## Revision after the amendment's design review (2026-12-03, before any recomputed number; review in `crosscheck-design-review/round1-review.md`)
The reviewer (fresh Opus subagent, packet = both amendments, code, specs and the retro-review findings) found the N1 fix correct and raised 8 problems for Q1 (3 major). Responses:
1. (major) Keeping the stored targets leaves the real N2 damage: targets collapse at the bracket, some models lose all rare targets, others count one rare target several times. **Fixed:** full recomputation, `run_main_v2.py`: bracket [-400, 400] (inside the histogram range), all four estimators rerun with their frozen seeds (grad_is v2 with its own stream), same models and target draws. Results in `results_v2/`. The analysis reports rare and distinct rare targets per model and any target still at the bracket. Change 2 above (reuse stored targets, `--no-clipped`) is withdrawn.
2. (major) H1 is decided by ce_is. **Accepted:** H1 is reported by its frozen rule with the note that H1c is a result about this CE implementation; H1a and H1b are reported as the informative part. The H1 forecast is not scored.
3. (major) H2's label hides that GLD is worse than the constant. **Fixed:** extra label "GLD worse than constant" when the upper bound of const - gld is below 0.
4. (minor) Interval width chosen after the stored numbers were known. **Fixed:** both 97.5% (primary, as the spec says) and 95% are reported.
5. (minor) The new test passes with Adam disabled. **Fixed:** the test now requires Adam to move by more than 0.5 and improve the objective, and checks v2 on the analytic Gaussian case.
6. (minor) `--no-clipped` shifts the constant baseline. **Moot** (withdrawn).
7. (minor) H3 still prints a verdict. **Fixed:** H3 is reported as a descriptive interaction, no verdict.
8. (minor) Forecasts are not blind. **Accepted:** the forecasts above are not scored.

## Round-2 review of the revised amendment (verdict: run as is, 6 minors; `crosscheck-design-review/round2-review.md`)
1. Reproduction check: on targets not clipped in v1, the unchanged estimators (naive, gld, ce_is) must reproduce the stored v1 values (rel. tol 1e-9) if their seeds match. **Added:** `compare_v1_v2.py`.
2. Targets change for clipped draws, so v1 and v2 numbers differ beyond grad_is. **Added:** `compare_v1_v2.py` reports v1 vs v2 means on unclipped targets.
3. The constant baseline has a design-implied error (about 0.545 in log10 units on rare D targets). **Noted** in the results.
4. Verdict keys read as findings. **Fixed:** key renamed to `frozen_rule_output`; labels computed from the numbers.
5. Withdrawn rules still read as active. **Fixed:** marked inline above.
6. `per_model_rare` skipped seeds with no non-excluded targets. **Fixed:** it loops over all seeds.
