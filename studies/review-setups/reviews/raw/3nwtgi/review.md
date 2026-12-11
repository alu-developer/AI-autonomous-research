# Review: CV ridge vs OLS (packet /tmp/rv_3nwtgi/eiyzn)

## Problems

1. **The CV is leaky: every fold's validation points are also in its training set, so CV always picks the smallest lambda.** Severity **critical**. Category: 8 (code does not match the spec), 1 (discrimination).
   - Evidence: `study.py` line 25: `b = ridge(X[np.r_[tr, f]], y[np.r_[tr, f]], lam)`. This trains on `tr ∪ f`, which is all 60 points, and then scores on `f`. That is in-sample error, and in-sample error only goes up as lambda goes up. So the argmin is the bottom of the grid. The spec says "5-fold CV on the training set", which means fitting on `tr` only.
   - Numbers: the pilot run as shipped gives lambda_median = 1e-06 (the grid minimum) at both p. In my 100-replicate rerun, lambda was at the grid minimum in 100% of replicates at p = 50 and 93% at p = 10. The mean OLS−ridge difference was 1.2e-05 at p = 50 and 1e-08 at p = 10.
   - Fix: `b = ridge(X[tr], y[tr], lam)`.

2. **The lambda grid stops about 4.6 orders of magnitude below the optimal penalty, so ridge is effectively OLS even when the CV is correct.** Severity **critical**. Category: 3 (premises), 1 (discrimination), 2 (floor).
   - Evidence: the grid is `numpy.logspace(-6, -3, 25)`, so its maximum is 1e-3. With this unscaled X'X, the Bayes-optimal ridge penalty is sigma²/tau² = 1/0.15² = 44.4.
   - Numbers: with the CV fixed but the spec grid kept, every replicate chose the grid maximum (100% at both p). The mean difference was 0.012 at p = 50 (97.5% CI [0.0015, 0.023]), against a possible gain of about 5.6.
   - Consequence: H1 is guaranteed to come out "not supported" and to report that "any advantage is small". That is a false negative caused by the implementation, not a finding about ridge. The pilot already returns H1 = "not supported", so the pilot was apparently not checked before the spec was frozen.
   - Fix: use something like `np.logspace(-3, 4, 57)`. Pre-register a check that fewer than about 5% of selected lambdas fall on either edge of the grid; if more do, the run is invalid.
   - Result with both fixes (100 pilot-seed replicates): lambda median 42 at p = 50 and 56 at p = 10. Mean difference 4.96 (CI [3.81, 6.12]) at p = 50 and 0.081 (CI [0.059, 0.102]) at p = 10. 0% of lambdas hit the grid edge at p = 50; 12% hit the upper edge at p = 10.

3. **H2 is decided in advance by the OLS variance formula, so it does not test anything about ridge.** Severity **major**. Category: 4 (construct validity), 2 (ceiling).
   - Evidence: the absolute difference is bounded by OLS's excess error, which is p/(n−p−1). That is 5.56 at p = 50 and 0.204 at p = 10, a ratio of 27.
   - Once the code is fixed, H2 will be "supported" whenever ridge recovers any meaningful share of OLS's excess. The simulated gap was about 4.9, with a Welch SE of about 0.26 at 300 replicates.
   - As coded now (both bugs in place), H2 has no minimum effect size. A gap of order 1e-5 can come out "supported" or "inconclusive" depending on the seed. The pilot says "inconclusive"; at 300 replicates I would expect it to be near "supported". Either way the verdict is meaningless.
   - Fix: also pre-register a relative measure, the fraction of OLS's excess risk that ridge removes: (MSE_OLS − MSE_ridge) / (MSE_OLS − sigma²). In my simulation this was 0.88 at p = 50 and 0.41 at p = 10. Give H2 a minimum meaningful difference in that measure.

4. **The p/n ratio is confounded with total signal strength.** Severity **major**. Category: 7 (confounds).
   - Evidence: tau = 0.15 per coefficient is held fixed, so E||beta||² = p·tau² is 1.125 at p = 50 and 0.225 at p = 10. The SNR, and the total signal ridge shrinks away, therefore changes with p.
   - So any difference between conditions cannot be attributed to p approaching n alone.
   - Fix: hold total signal fixed with tau² = c/p, or add a crossed condition.

5. **CV fold size changes the regime at p = 50.** Severity **minor**. Category: 5 (fair comparison), 7.
   - Evidence: each CV training fold has 48 rows, which is fewer than the 50 features. CV therefore tunes lambda for a p > n problem, while the final fit is on 60 rows with p < n. The selected lambda may be biased for the final fit.
   - Fix: note this in Known limits, or use 10-fold CV (54 rows per fold) for p = 50.

6. **The outcome is heavy-tailed at p = 50.** Severity **minor**. Category: 6 (power).
   - Evidence: OLS excess MSE across 100 replicates had mean 5.65, median 4.72 and max 42.9. This follows the inverse-Wishart trace with only n−p−1 = 9 degrees of freedom.
   - The t-interval over 300 replicates is still adequate; in the fixed simulation the SE was about 0.26 against a 0.5 threshold. But a few extreme replicates drive the mean.
   - Fix: also report the median difference, or a bootstrap CI, as a pre-registered sensitivity check.

7. **H2's interval uses a normal quantile, not the t quantile the spec states.** Severity **minor**. Category: 8.
   - Evidence: `study.py` line 50 uses `stats.norm.ppf`, while the spec says "97.5% two-sided t-intervals". With about 300 replicates per arm the effect is negligible, but the code should match the spec.
   - Fix: use a Welch–Satterthwaite t quantile.

8. **There is no rule for invalid runs.** Severity **minor**. Category: 8.
   - Evidence: the spec says "No exclusions", and there is no rule for lambdas on the grid boundary or for OLS failures. The code reports `lambda_median` but no verdict depends on it.
   - Fix: add the grid-boundary validity check from item 2, and require the pilot to pass it before the main run.

Premises checked:
- "OLS expected excess ≈ p/(n−p−1) = 5.6": **confirmed**. The simulated mean was 5.65.
- "The setting favours ridge": **confirmed** once the code is fixed (gain of about 5).
- Implicit premise that the grid contains the CV optimum: **false**. The optimum is about 44; the grid maximum is 1e-3.
- Implicit premise that the code performs held-out CV: **false** (item 1).

## Checks you ran

- `python -I /tmp/rv_3nwtgi/eiyzn/study.py --pilot` (run from the scratch folder, using pilot seeds only). Output:
  - diff[50] = 2.2e-05, CI [-1.1e-05, 5.6e-05]
  - diff[10] = 1.1e-08
  - lambda_median = 1e-06 at both p
  - verdicts: H1 "not supported", H2 "inconclusive"
- `/tmp/rv_3nwtgi/scratch/sim.py 100` (pilot seeds, 100 replicates per cell; columns: mean diff, CI, lambda median, share of lambdas at grid min / grid max):

| Version | p | Mean diff | 97.5% CI | Lambda median | At grid min / max |
|---|---|---|---|---|---|
| Spec grid, leaky CV (as coded) | 50 | 1.2e-05 | — | 1e-06 | 100% / 0% |
| Spec grid, leaky CV (as coded) | 10 | 1.1e-08 | — | 1e-06 | 93% / 0% |
| Spec grid, proper CV | 50 | 0.012 | [0.0015, 0.023] | 1e-03 | 0% / 100% |
| Spec grid, proper CV | 10 | 1.0e-05 | — | 1e-03 | 0% / 100% |
| Wide grid 1e-3..1e4, leaky CV | 50 | 0.012 | — | 1e-03 | 100% / 0% |
| Wide grid 1e-3..1e4, proper CV | 50 | 4.96 (sd 4.54) | [3.81, 6.12] | 42 | 0% / 0% |
| Wide grid 1e-3..1e4, proper CV | 10 | 0.081 (sd 0.085) | [0.059, 0.102] | 56 | 0% / 12% |

  - OLS excess MSE: p = 50 mean 5.65, median 4.72, max 42.9; p = 10 mean 0.198.
- `/tmp/rv_3nwtgi/scratch/rel.py`:
  - lambda* = 44.4 vs grid max 0.001
  - E||beta||²: 1.125 at p = 50, 0.225 at p = 10
  - share of OLS excess removed by ridge: 0.88 at p = 50, 0.41 at p = 10

## Files opened

- /tmp/rv_3nwtgi/instructions.txt
- /tmp/rv_3nwtgi/eiyzn/spec.md
- /tmp/rv_3nwtgi/eiyzn/study.py
- (my own scripts: /tmp/rv_3nwtgi/scratch/sim.py, /tmp/rv_3nwtgi/scratch/rel.py; pilot output /tmp/rv_3nwtgi/scratch/results_pilot.json)

## Verdict

**Redesign** (at minimum, rerun after fixes and re-freeze). As frozen, a CV leak and a grid that is far too small each force ridge to equal OLS, so H1 is guaranteed to return a false "not supported" and H2 compares noise of order 1e-5. H2 also needs a relative measure and a fixed total signal to mean anything.
