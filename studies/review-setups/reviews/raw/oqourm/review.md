# Review of the frozen spec "Complete-case OLS under MCAR" (/tmp/rv_oqourm/mdjps)

## Problems

1. **Both verdicts are settled before the run: the study is a code check, not an experiment.** Severity: **major**. Category: Discrimination / Power and thresholds.
   Evidence: With MCAR deletion that does not depend on (x, y), the complete-case data are an i.i.d. sample of the same Gaussian linear model with random size m. Given m, the OLS slope is exactly unbiased and the t-interval has exact 95% coverage (normal errors, fixed design conditional on x). So the true values are bias = 0 and coverage = 0.950 *by theorem*. My computation: the per-data-set slope SD is about 0.085, so the MC SE of the mean bias is 0.00135 and the 97.5% CI half-width is 0.0030. H2 is "supported" when the count is 3762..3850 of 4000 (0.9405..0.9625), and P(supported | true coverage 0.95) = 0.997. My simulation (seed 7, 4,000 reps) gave bias +0.0011 (SE 0.0014) and coverage 0.9488. The only ways to get a verdict other than "supported" are an implementation bug or an extreme 0.3% Monte Carlo draw. That is fine if the stated goal is "verify a textbook result". But the spec frames it as an open question ("is complete-case regression unbiased ...?"), and the result would look like empirical evidence for something that is already a theorem.
   Fix: State in the spec that this is a verification or sanity benchmark with a known answer (bias 0, coverage 0.95 exactly). Alternatively, add conditions where the answer is not known in advance (see items 2 and 3).

2. **There is no contrasting condition, so the measurement cannot show that MCAR is what matters.** Severity: **major**. Category: Construct validity / Confounds.
   Evidence: The question singles out MCAR, and the hypotheses read "unbiased ... when the predictor is MCAR". But complete-case regression of y on x is also unbiased when the missingness of x depends on x itself (MAR on x / covariate-dependent). My check with P(missing) = logistic(-1 + 1.5x), about 32% missing, gave bias -0.0001 (SE 0.0016) and coverage 0.949, which is indistinguishable from MCAR. Missingness that depends on y gives bias -0.176 and coverage 0.626. A reader could take "supported under MCAR" to mean that MCAR is the condition that makes it work. The actual condition is that missingness is independent of y given x, and this design cannot show that.
   Fix: Either narrow the claim ("under MCAR, as one sufficient case"), or add pre-registered arms: covariate-dependent missingness (expected unbiased) and outcome-dependent missingness (expected biased). Those arms make the measurement discriminating and the construct match the mechanism.

3. **The H2 equivalence band is too wide to detect realistic miscalibration.** Severity: **major** (for H2's informativeness). Category: Power and thresholds / Construct validity.
   Evidence: [0.93, 0.97] together with the 99% CP interval means "supported" is returned for observed coverage anywhere in 0.9405..0.9625. Common implementation errors therefore pass. Using a z quantile instead of t(m-2) gives coverage 0.948 analytically (0.9458 simulated), and P(supported) stays above 0.98. A true coverage of 0.94 still passes 46% of the time. The H1 band (+-0.02, about 15 MC SEs) is just as loose: any bias with |bias| < 0.017 is "supported". The bounds are achievable, but they are far looser than what the 4,000 reps can resolve (CI half-widths 0.003 for bias and 0.009 for coverage), so the test is not checking what "calibrated" usually means.
   Fix: Justify the bounds from a substantive tolerance. Or tighten them to what the reps can resolve, e.g. coverage [0.94, 0.96] with about 20,000 reps (CP 99% half-width ~0.004), and bias +-0.01. Also add a positive-control arm (e.g. the z-interval, or missingness that depends on y) to show the test can return "not supported".

4. **The claim is limited to one tiny corner while being worded generally.** Severity: **minor**. Category: Construct validity.
   Evidence: Fixed n = 200, a 30% rate, Gaussian x and e, homoskedastic errors, and a strong signal (R^2 = 0.8). The "Known limits" line acknowledges this, but the question sentence does not. Small m (where df matters), heteroskedastic errors and heavy tails are where complete-case intervals actually fail.
   Fix: Restrict the wording of the question to this setting, or add a small factorial (n in {30, 200}, rate in {0.1, 0.5}, heteroskedastic errors).

5. **Unexplained mix of confidence levels and no multiplicity statement.** Severity: **minor**. Category: Rules left open.
   Evidence: The spec uses a 97.5% t-interval for bias and a 99% CP interval for coverage. These do not look like a Bonferroni split of a common alpha (that would be 97.5% for both at alpha 0.05). The choice has no rationale in the spec. Code matches the spec (`stats.t.ppf(0.9875, R-1)`, `cp(k, R)` with level 0.99).
   Fix: State the familywise alpha and the split, e.g. 97.5% for both.

6. **Mixed-sign rules for "not supported" are fine. Results-file and seed handling were checked and match the spec.** Severity: **minor** (informational). Category: Code vs spec.
   Evidence: The main run uses seeds [20261203, r, 0], the pilot uses [20261203, r, 1], with 4,000 and 200 reps, as stated. Verdict logic matches the spec text. The <3 complete-cases stop has probability ~ 0 (m ~ Bin(200, 0.7)). The pilot's 200 reps can never yield H2 "supported": its CP interval is about +-0.04, and the pilot returned "inconclusive" (0.916, 0.990). So the pilot gives no information on whether H2 can be supported. That is harmless but should be noted. The script writes results_<mode>.json to the CWD, which is unstated.
   Fix: Note in the spec that the pilot is a smoke test only. Write outputs to a fixed path.

## Checks you ran
- `python3 /tmp/rv_oqourm/mdjps/study.py --pilot` (pilot seeds only), run from scratch: bias -0.0034 [-0.0168, 0.0100], coverage 0.965, CP99 [0.916, 0.990]; H1 supported, H2 inconclusive.
- `/tmp/rv_oqourm/scratch/alt.py` (own seed 7, 4,000 reps, same estimator):
  - MCAR: bias +0.0011 (SE 0.00136), coverage 0.9488
  - x-dependent missingness: bias -0.0001 (SE 0.0016), coverage 0.9490
  - y-dependent missingness: bias -0.1761, coverage 0.626
  - MCAR with z-quantile: coverage 0.9458
- Analytic checks (scipy):
  - H2 is supported iff k is in 3762..3850 of 4000.
  - P(H2 supported) for true coverage 0.95, 0.948, 0.94, 0.935, 0.96: 0.997, 0.984, 0.464, 0.083, 0.801.
  - Slope SD ~0.0854, MC SE 0.00135, 97.5% half-width 0.0030.
  - z-interval coverage at df 138: 0.9480.

## Files opened
- /tmp/rv_oqourm/instructions.txt
- /tmp/rv_oqourm/mdjps/spec.md
- /tmp/rv_oqourm/mdjps/study.py
- (written by me) /tmp/rv_oqourm/scratch/forecasts.md, /tmp/rv_oqourm/scratch/alt.py; the pilot wrote /tmp/rv_oqourm/scratch/results_pilot.json

## Verdict
**Run after fixes.** The code is correct and matches the spec, but both verdicts are already fixed by theory. Before running, relabel the study as a verification benchmark, or add arms where it could fail (x-dependent, y-dependent and z-interval conditions) and tighten the bounds so the "supported" verdicts mean something.
